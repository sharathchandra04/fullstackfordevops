# Lesson 18 — Server-Side Template Injection (SSTI)

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The injection that skips the query and goes straight for code**
Every injection so far manipulated a *query* — SQL, Mongo, LDAP. SSTI is what happens when user input lands not in a query but in a **template**: the string with placeholders (`Hello {{ name }}!`) that the server renders into a page or email. Templates are supposed to receive user input as a **value** passed into a fixed template. SSTI is the bug where the input becomes **part of the template itself** — and a template engine is not a database. It is a small programming environment. Data becoming structure here doesn't mean a bent query; it means **expressions evaluated on the server, in the server's language, with the server's privileges.**

**The vulnerable line**
```python
# Flask/Jinja2 — the template is a fixed file, name is a value: SAFE pattern
render_template("hello.html", name=user_input)

# The bug — the input is glued INTO the template string, then rendered:
render_template_string("Hello " + user_input + "!")
```
That second form appears in the wild constantly: personalised emails, PDF/invoice generators, CMS "customise your page" features, error pages that echo input, admin-built notification templates. Anywhere a developer builds a template out of strings, user input can end up *inside* the `{{ }}` machinery instead of beside it.

**Detection: the arithmetic fingerprint**
The classic probe is math that only an engine would compute:
```
input:  {{7*7}}
page shows:  49        → the engine EVALUATED your expression. SSTI.
page shows:  {{7*7}}   → it was printed as text. Safe (this time).
```
Attackers vary the syntax per engine — `{{ }}` (Jinja2, Twig), `${ }` (FreeMarker, Thymeleaf), `<%= %>` (ERB), `#{ }` (Pug) — because identifying *which* engine renders the page tells them exactly which object model they can now walk.

**The escalation: from `{{7*7}}` to remote code execution**
Template expressions can usually reach *objects*, and objects in a dynamic language form a ladder. The well-known Jinja2 shape, conceptually:
```
{{ ''.__class__.__mro__[1].__subclasses__() }}
```
Read it as a walk: start from a string literal → its class → the class hierarchy → **every class loaded in the process** — file objects, process objects, the machinery that runs commands. The attacker isn't "escaping a sandbox" so much as discovering there never was one: the template engine was designed to let *developers* reach application objects, and the injected template is now written by the attacker. From the right class, the path ends at reading files (`/etc/passwd`, config, secrets) or executing OS commands — full **RCE**, the same end-state as #5's command injection, reached through a page template. Engines differ in how long the ladder is (Twig, FreeMarker, Velocity, Smarty all have their own), but the shape is universal: **expression → object graph → dangerous capability.**

**Why it happens**
Same family root as #1/#16/#17, one level up: a value was handed to a parser — but this parser is a *language runtime*, not a query language. The developer's mental model was "it's just a greeting string." The engine's model was "this is a program; I execute programs."

**The fix**
1. **Never build templates from user input.** Templates are code — authored by developers, stored as files, reviewed like code. User input enters only as *context values* passed into a fixed template. This single rule prevents SSTI the way parameterised queries prevent SQLi: the structure/data separation, fourth dialect.
2. **If users genuinely must customise templates** (email builders, CMS themes): use a **logic-less or sandboxed engine** designed for untrusted templates (e.g. Mustache-style engines with no expression evaluation, or an engine's explicit sandbox mode), and treat even that as defence in depth, not a guarantee — sandbox escapes are a long CVE tradition.
3. **Don't echo input through rendering at all** where plain text will do: if the feature is "show the user's name," string substitution — not a template render — is the right tool.
4. **Least privilege + egress control** on the app process (the #5/#8 containment pattern): SSTI's endgame is command execution and outbound calls; a process that can do neither turns RCE into a dead end.

**Placement in the family:** SQLi bends a query, NoSQLi bends a query object, LDAPi bends a filter — SSTI is where the injected parser stops answering questions and starts *running programs*. It is the bridge from the injection lessons to the code-execution lessons (#20/#21 deserialization, same destination by a different road).

Next is **#19 — XML External Entity (XXE)**: one more parser, one more betrayal — the XML parser that helpfully fetches files and URLs on the attacker's behalf.

---

## Memory Map — #18 SSTI (tiny)

```
#18 SSTI — injection into a TEMPLATE: the parser is a RUNTIME
  safe:   render_template("hello.html", name=input)  input = VALUE
  bug:    render_template_string("Hello " + input)   input = TEMPLATE
  appears in: custom emails, PDF/invoice generators, CMS themes,
              error pages echoing input

DETECTION probe:  {{7*7}}
  page shows 49      → engine EVALUATED it → SSTI
  page shows {{7*7}} → printed as text → safe here
  syntax fingerprints the engine: {{ }} Jinja2/Twig · ${ } FreeMarker
                                  <%= %> ERB · #{ } Pug

ESCALATION (why it's RCE, not a bent query)
  expression → OBJECTS → the object graph ladder, e.g. Jinja2:
  ''.__class__.__mro__[1].__subclasses__() → every loaded class →
  file objects / process objects → read files, run commands
  no sandbox to escape: engines are BUILT to reach app objects —
  the attacker just became the template's author

FIX
  NEVER build templates from user input — templates are CODE:
    fixed files, input only as context values (= parameterised
    queries, fourth dialect: separate structure from data)
  users must customise → logic-less/sandboxed engine (Mustache-type)
    + still defence-in-depth, sandbox escapes are a CVE tradition
  plain echo needed → string substitution, not a template render
  least privilege + egress control: starve the RCE endgame

THREAD: #1 query · #16 query-object · #17 filter · #18 PROGRAM —
  each parser up the ladder interprets MORE. Spot the parser,
  know the blast radius.
NEIGHBOURS: #5 command injection = same RCE end-state · #19 XXE
            (a parser that fetches files/URLs for the attacker)
```
