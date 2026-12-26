# Lesson 19 — XML External Entity (XXE)

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**The parser that does favours for the attacker**
The injection family so far bent interpreters. XXE is a cousin with a different mechanism: not syntax smuggled into a query, but a **feature** of the XML standard itself, switched on by default in older parsers. XML lets a document *define its own entities* (named values) in a header block called the DTD — and an entity can be **external**: "the value of this name lives at this file/URL; go fetch it." If the application parses attacker-supplied XML with external entities enabled, the parser obediently reads local files or makes network requests **as the server**, and splices the results into the document. The attacker never escapes anything. They just use the parser exactly as designed — against its owner.

**The payload — small enough to memorise**
```xml
<?xml version="1.0"?>
<!DOCTYPE order [ <!ENTITY xxe SYSTEM "file:///etc/passwd"> ]>
<order><item>&xxe;</item></order>
```
Step by step: the `DOCTYPE` declares an entity named `xxe` whose value is not written here — it is the **contents of `/etc/passwd`**, to be loaded when referenced. The body then references `&xxe;` wherever the app expects a value, and the parser substitutes the file's contents. Wherever the app echoes parsed values (an order summary, an error message, a stored record someone views), the file's contents come out. Swap the target and the same shape steals app config, source code, cloud-era files, or internal keys:
```
"file:///app/config.py"        "file:///home/user/.ssh/id_rsa"
```

**The three faces of XXE**
1. **Classic / in-band** (above): the file contents return in the response. Needs the app to reflect parsed data.
2. **SSRF by parser**: point the entity at a URL instead of a file — `SYSTEM "http://169.254.169.254/latest/meta-data/"` — and the XML parser becomes the SSRF engine from #8: the *server* fetches internal addresses, cloud metadata, admin endpoints, and the response is spliced into the document. Two lessons, one request.
3. **Blind / out-of-band**: nothing is reflected, so the attacker makes the parser carry the data out: define an external DTD on the attacker's server that builds a URL like `http://attacker.example/leaked?d=<file contents>` and forces the parser to request it — the stolen data arrives in the attacker's web logs. (Parameter entities, `%`, are the mechanism; the idea is what matters: if the parser will fetch one URL, it can be made to fetch one *containing the secret*.) A cousin in the same family: the **billion laughs** — nested entities expanding exponentially (`lol`, `lol2` = ten `lol`s…) until the parser eats all memory: XXE's denial-of-service sibling.

**Where attacker XML actually reaches parsers**
File uploads (SVG images are XML — a classic carrier; also DOCX/XLSX, which are ZIPs of XML), SOAP APIs, RSS/Atom feeds, SAML responses, "import your data" features, and any API that still accepts `application/xml`. The common thread: XML arriving from outside, parsed by a library whose defaults were written in a more trusting decade.

**Why it happens**
Not developer carelessness with a string this time — a **dangerous default**. Many parsers historically enabled DTDs and external entities out of the box, and the developer who writes `parse(uploadedFile)` never sees a setting to question. The lesson generalises grimly: *every parser you feed untrusted input to has a feature list, and the dangerous entries on it are your attack surface whether you know they exist or not.*

**The fix**
1. **Disable DTDs entirely** if the application doesn't need them — most don't. No DTD, no entities, no XXE. (Java's `XMLInputFactory` / `DocumentBuilderFactory`, Python's parsers, .NET — all have the switch; modern frameworks increasingly default it off. The fix is one configuration, per parser.)
2. If DTDs are unavoidable: disable **external** entities specifically (general + parameter), and disallow `file:`/`http:` resolution — internal entities only.
3. **Prefer JSON** for APIs that don't need XML at all: no entities exist in JSON's world. (JSON has its own lessons — #16, #20 — but this particular door doesn't exist there.)
4. **Use a hardened/patched parser**, and treat SVG/DOCX uploads as what they are: XML documents from strangers, parsed under the same rules.
5. Containment as always: the app process shouldn't be able to read `~/.ssh` or reach the metadata endpoint in the first place — least privilege + egress control (#8) cap the blast radius even if a parser somewhere was missed.

**Thread check:** #1–#18 were "data became structure in an interpreter." XXE is "the interpreter had a fetch-and-include feature and used it for whoever asked." Different mechanism, same moral: **know what your parsers will do with hostile input — all of what they'll do, not just the part you use.**

Next is **#20 — Insecure Deserialization (Web)**: the parser's final form — input that doesn't just fetch or execute expressions, but rebuilds *live objects* with attacker-chosen state.

---

## Memory Map — #19 XXE (tiny)

```
#19 XXE — the XML parser fetches files/URLs for whoever asks
  mechanism: NOT smuggled syntax — a FEATURE: XML entities can be
  EXTERNAL: "this value lives at file/URL — go get it" (the DTD)

PAYLOAD (memorise the shape)
  <!DOCTYPE order [ <!ENTITY xxe SYSTEM "file:///etc/passwd"> ]>
  <order><item>&xxe;</item></order>
  → parser substitutes the FILE CONTENTS wherever &xxe; appears
  targets: /etc/passwd · app config/source · ~/.ssh keys

THREE FACES
  in-band .... file contents echoed back in the response
  SSRF ....... SYSTEM "http://169.254.169.254/…" — parser becomes
               the #8 SSRF engine; metadata/internal services hit
  blind/OOB .. external DTD builds attacker URL CONTAINING the data
               → parser phones it home (attacker reads web logs)
  cousin: BILLION LAUGHS — nested entities expand → memory DoS

CARRIERS: SVG uploads (SVG is XML), DOCX/XLSX (ZIP of XML), SOAP,
  RSS, SAML, import features, any application/xml endpoint

WHY: a dangerous DEFAULT — old parsers shipped with DTDs/external
  entities ON; developer just called parse(file). Every parser's
  full feature list is attack surface, known or not.

FIX
  DISABLE DTDs entirely (most apps don't need them) — per-parser
    switch; if DTDs stay: external entities OFF (general + param)
  prefer JSON for APIs (no entity door exists there)
  patched/hardened parser; uploads ARE untrusted XML — treat so
  least privilege + egress control cap a missed parser (#8)

THREAD: #1–18 data→structure · #19 the parser had a fetch feature
  and used it for the attacker. Know ALL your parser can do.
NEIGHBOURS: #8 SSRF (same internal-fetch prize) · #20 deserialization
            (input rebuilds live objects)
```

---

### Follow-up — what an XML parser is, where it lives, and `application/xml` (user's question, 2026-12-25)

**What a parser is, in one line:** a parser is the library that turns a *text document* into *live data structures* the program can use. XML arrives as characters; code needs objects ("give me the `<item>` values"). The parser reads the text, checks it against XML's rules, and hands back a tree of elements/attributes/values. Every format has one — a JSON parser does the same job for JSON — and XXE exists because the XML parser's job description historically included resolving entities, including external ones.

**Where they live — inside your stack, not on a server of their own:**
- **In the language runtime / standard library:** Python's `xml.etree.ElementTree` and `lxml`; Java's `DocumentBuilderFactory`, SAX, JAXB (built into the JDK's ecosystem); .NET's `XmlDocument`/`XmlReader`; PHP's SimpleXML/libxml; Ruby's REXML; Node's `xml2js`/`fast-xml-parser` (installed packages).
- **Inside frameworks:** Spring, Flask/Django extensions, and SOAP stacks call those libraries for you — you may never type the parser's name while it parses on your behalf.
- **Inside other software you touch daily:** the browser (parses XML/SVG), Microsoft Office (DOCX/XLSX are XML inside a ZIP), Android (layout files), build tools (Maven's `pom.xml`, Gradle/Android manifests), config systems everywhere.

So "the parser" is never a separate box — it is a function call inside the application process, running with the application's permissions. That's precisely why XXE is dangerous: the parser fetches files *as the app*.

**What `application/xml` means:** it's the HTTP **Content-Type header** — the label on the envelope saying "the body of this request is XML; parse it as XML." When an API accepts `Content-Type: application/xml`, it is announcing "send me XML and my parser will read it" — which is exactly the door an XXE payload walks through. `application/json` is the same idea for JSON. The header decides *which parser wakes up*.

**"Have I used one?" — almost certainly yes, indirectly:**
- Any **SAML single sign-on** login (Okta/Azure AD style enterprise SSO — banking/fintech stacks are full of it): the login response is XML, parsed by your app's parser.
- Any **SOAP** service call (older bank/enterprise APIs): request and response are XML envelopes.
- Uploading or generating an **SVG**, or reading a **DOCX/XLSX** programmatically.
- Java work: Maven reading `pom.xml`, Spring reading XML config — a parser ran, even though you never called it directly.
- Even **RSS feeds and sitemaps** in web work.

You don't need to have written `parse()` yourself — if your application accepted XML in any of those shapes, a parser inside your process read it, and its entity settings were your XXE exposure.
