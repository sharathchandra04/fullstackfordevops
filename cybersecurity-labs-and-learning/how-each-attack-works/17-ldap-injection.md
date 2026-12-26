# Lesson 17 — LDAP Injection

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The third sibling — same disease, in the directory**
#1 injected into SQL (strings), #16 into JSON queries (operators). #17 injects into **LDAP filters** — the query language of directory services (Active Directory, OpenLDAP) that hold an organisation's identities: users, groups, roles, who may touch what. The pattern should now feel familiar before we even start: user input is glued into a query string, the input contains characters that are *syntax* in that language, and the query's meaning changes. The only new thing is what's on the other side of the boundary — not a database of records, but the **map of the whole organisation**.

**LDAP filter syntax in 20 seconds**
A search filter looks like this — prefix notation, parentheses everywhere:
```
(&(uid=sharath)(userPassword=secret))     AND: user AND password match
(|(uid=admin)(uid=root))                   OR: either user
(uid=*)                                    * = wildcard: any value present
(!(uid=guest))                             NOT
```
A typical vulnerable login builds the filter by concatenation:
```
filter = "(&(uid=" + username + ")(userPassword=" + password + "))"
```

**The attack: close the bracket, rewrite the logic**
Username input: `admin)(|(uid=*))` — or the cleaner classic, username `*` with anything as password, or:
```
username:  admin))(|(uid=*
password:  whatever
resulting filter:
(&(uid=admin))(|(uid=*)(userPassword=whatever))
```
However the exact parenthesis-juggling lands, the meaning flips the same way as #1's `' OR '1'='1`: a clause the attacker controls makes the filter match on terms they choose. The all-purpose character is the same family as SQL's quote:
- `*` — wildcard: `uid=*` matches *any* user; password `*` matches *any* password value → authentication bypass.
- `(` `)` — open/close filter clauses: escape the intended condition and start a new one.
- `&` `|` `!` — boolean operators: glue conditions together (`|`) so *one* true clause is enough, exactly OR-injection in a new syntax.
- `\` and NUL — escape-sequence and parser-confusion tricks against some directory servers.

**Blind extraction, third verse**
Like #1's blind SQLi and #16's `$regex` oracle, LDAP answers yes/no questions one filter at a time: filters like `(uid=admin)(userPassword=a*)`, then `ab*`, `abc*`… each "did it return the user?" response leaks one more character of a target attribute — passwords (where readable), email addresses, group memberships, phone numbers — spelled out of the directory one letter at a time, no bulk dump needed.

**Impact — why the directory is a prize target**
LDAP usually fronts **authentication for everything** (SSO, VPN, internal apps all ask the same directory), so a bypass is rarely one app — it's the keys to the estate. And even short of bypass, enumeration of the directory is an attacker's org chart: valid usernames for #11/#12/#15, group memberships showing who the admins are, and attributes (titles, managers, emails) that fuel targeted phishing.

**The fix — the family fix, third dialect**
1. **Escape LDAP special characters in user input** before it enters a filter — `* ( ) \ NUL` (and `/` in distinguished names) must be encoded so the directory reads them as *literal characters*, not syntax. Use the LDAP library's filter-escape function, never hand-rolled replacement. This is the exact analogue of #1's escaping — and carries the same warning: escaping is the fragile option…
2. **…so prefer parameterised/structured query APIs** where the library builds the filter from separate values (the LDAP world's prepared statements): the filter structure is fixed, values are bound as data.
3. **Allowlist validation**: usernames have a known shape (letters, digits, a few symbols) — reject anything outside it before the query is even built.
4. **Least privilege on the bind account**: the app's LDAP identity should be able to *search the login subtree and nothing more* — no write, no broad attribute reads — so even a successful injection finds a nearly empty room. And never let the directory return password attributes to application queries at all.

**The thread, now three lessons long:** SQL, Mongo operators, LDAP filters — three syntaxes, one bug: **input that was supposed to be a value arrived as structure.** If you can spot *which parser will interpret this string/object next*, you can predict the injection class before you know its name. That instinct is the real lesson of the injection family.

Next is **#18 — Server-Side Template Injection (SSTI)**: the injection that doesn't stop at a query — it lands inside the template engine and executes code on the server.

---

## Memory Map — #17 LDAP Injection (tiny)

```
#17 LDAP INJECTION — #1's disease, third dialect: the DIRECTORY
  target: LDAP (Active Directory / OpenLDAP) — users, groups, roles;
          it fronts auth for SSO/VPN/apps, so bypass = the estate
  filter syntax: (&(uid=x)(userPassword=y)) AND · | OR · ! NOT
                 * = wildcard "any value present"
  vulnerable build: string-glued filter, as always

THE PAYLOAD CHARS (LDAP's version of SQL's quote)
  * ... uid=* / password=* → matches ANY → auth bypass
  ( ) . break out of the clause, start a new one
  & | !  boolean glue: |( makes ONE true clause enough ('OR 1=1')
  BLIND: (userPassword=a*) → ab* → abc*… oracle spells out
         attributes letter by letter (#1 blind, #16 $regex, again)

PRIZE: even without bypass — enumeration = attacker's org chart:
  valid usernames (feed #11/#12/#15), admin groups, phishing data

FIX (family fix, third time)
  ESCAPE * ( ) \ NUL with the library's filter-escape (fragile…)
  PREFER parameterised filter APIs = LDAP's prepared statements
  ALLOWLIST the username shape before building anything
  LEAST-PRIVILEGE bind account: search-only, tiny subtree,
    password attributes never returned to app queries

THREAD of the injection family (#1 · #16 · #17):
  input meant to be a VALUE arrived as STRUCTURE — three syntaxes,
  one bug. Spot the next PARSER and you predict the injection.
NEIGHBOURS: #16 NoSQL (objects) · #18 SSTI (templates run code)
```
