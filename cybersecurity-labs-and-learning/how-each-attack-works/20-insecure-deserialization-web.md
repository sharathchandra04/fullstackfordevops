# Lesson 20 — Insecure Deserialization (Web)

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Serialization first — the innocent half**
Programs constantly need to turn a live object (a user session, a shopping cart, a settings record) into a flat stream of bytes/text so it can be stored, sent, or put in a cookie — and later rebuilt. **Serializing** = object → bytes. **Deserializing** = bytes → object. Every language has it: Python `pickle`, Java's native serialization, PHP `serialize()`, .NET formatters, Ruby Marshal — plus "data-only" formats like JSON that rebuild *plain data*, not live objects. The distinction between those two kinds is the entire lesson.

**The flaw: rebuilding live objects from bytes the attacker controls**
Native deserialization doesn't just restore *values* — it restores **objects of attacker-chosen classes with attacker-chosen field values**, and the rebuilding process itself runs code: constructors, magic methods, "gadget" hooks that fire during or just after deserialization (`__reduce__`/`__setstate__` in Python pickle, `readObject` in Java, `__wakeup`/`__unserialize` in PHP). So if an application deserializes input it doesn't fully control — a cookie, a hidden form field, a "remember me" token, an API body, a message-queue payload — the attacker is no longer sending *data*. They are **handing the server a blueprint for objects to construct**, and construction itself can be the weapon.

**How it escalates — three levels**
1. **State tampering (the gentle version):** the blob holds a plain object like `{"user": "sharath", "is_admin": false}` and the app trusts it after decoding. Attacker flips the flag → instant privilege escalation (this is #3 Broken Access Control wearing a serialized costume — and note: base64 is an *encoding*, not protection; anyone can decode, edit, re-encode).
2. **Logic abuse:** attacker-chosen field values put a legitimately-rebuilt object into a state the application never creates itself — negative quantities, foreign user IDs, expired-but-valid flags — and downstream code trusts the object because "it came from inside."
3. **Gadget chains → RCE (the famous version):** real applications load dozens of libraries; some classes in them have deserialization hooks that do things — open files, make requests, run evaluators — when fed crafted state. A **gadget chain** links several such innocent-looking hooks so that merely *deserializing* the blob walks from one to the next and ends in code execution. The attacker needs no bug in *your* classes — only one reachable gadget chain in your dependency tree and one endpoint that deserializes their bytes. This is why Java deserialization produced some of the worst enterprise CVEs of the last decade (the Apache Commons Collections chain, WebLogic/JBoss incidents): the payload is just bytes; the *classpath* is the weapon.

**Where the blobs hide**
Cookies carrying serialized session objects (the classic "remember me" token), hidden form fields, view-state blobs (older .NET/JSF apps), API parameters, inter-service messages, cached objects in Redis/memcached that a lower-privilege service can write and a higher-privilege one reads. Anywhere bytes cross from *less trusted* to *more trusted* and get rebuilt as objects.

**Why it happens**
Because serialization is *convenient*: the object already exists; pickling it is one line; rebuilding it is one line. The developer's model is "it's my own object coming back to me." But once the bytes have left the server — into a cookie, a browser, a queue — they are **input**, and input that specifies *which classes to instantiate* is code-shaped input. Same family moral as the whole course, sharpest form yet: the parser didn't just interpret the data; it *built a machine out of it*.

**The fix**
1. **Never deserialize untrusted input with native object serializers.** Full stop for pickle/Java-native/PHP-serialize/Marshal on anything a user can touch. This is the "don't build templates from input" rule (#18) at object level.
2. **Use data-only formats (JSON) and rebuild objects yourself:** parse plain fields, then construct *your* object with *your* code, validating every field (types, ranges, ownership — the #16 cast-and-validate discipline). The attacker can then only ever supply *values*, never *classes*.
3. **If serialized blobs must cross a trust boundary, sign them** (HMAC with a server-only key) and verify *before* deserializing — tampering (level 1 and 2) dies immediately; treat an unsigned blob the way #9 treats a client-supplied session ID: never acceptable. (Encryption without integrity doesn't count — malleable ciphertext still edits.)
4. **Keep gadget surface small:** fewer unused libraries = fewer chains; patch deserialization CVEs urgently — they are RCE-class by definition.
5. **Monitor for the smell:** type/class names appearing in user-supplied blobs, deserialization exceptions spiking — someone is probing the rebuild machinery.

**The bridge:** #21 is this same lesson without the "(Web)" — deserialization attacks in their general form (native formats, message queues, thick clients), and how the gadget-chain idea generalises. #20 is the web-facing instance: cookies and tokens rebuilt as objects.

Next is **#21 — Deserialization Attack**: the general case, beyond the browser.

---

## Memory Map — #20 Insecure Deserialization, Web (tiny)

```
#20 INSECURE DESERIALIZATION (web) — bytes that rebuild OBJECTS
  serialize = object → bytes · deserialize = bytes → object
  two kinds: DATA-only (JSON → plain fields) vs NATIVE (pickle,
  Java serialize, PHP serialize, Marshal → LIVE objects + hooks)

THE FLAW: native rebuild honours attacker-chosen CLASS + FIELDS,
  and rebuilding RUNS CODE — constructors, magic hooks:
  __setstate__/__reduce__ (pickle) · readObject (Java) · __wakeup (PHP)
  → the input isn't data; it's a blueprint for objects to construct

ESCALATION LADDER
  1 state tamper: {"is_admin": false} → flip → true (base64 is an
    ENCODING, not protection — decode, edit, re-encode)  [cf. #3]
  2 logic abuse: object rebuilt in a state the app never creates
  3 GADGET CHAIN → RCE: hooks in LIBRARY classes chained so mere
    deserialization ends in code execution. Payload = bytes;
    the CLASSPATH is the weapon (Commons Collections, WebLogic…)

HIDING PLACES: session/"remember me" cookies, hidden fields,
  view-state, API params, queue/cache blobs crossing trust lines

FIX
  NEVER native-deserialize untrusted input (pickle/Java/PHP/Ruby)
  JSON + rebuild the object YOURSELF, validating every field (#16)
  blob must cross a boundary → SIGN it (HMAC, server key), verify
    BEFORE rebuilding — unsigned blob = client-supplied session ID (#9)
  shrink the gadget surface: fewer deps, patch these CVEs first
  watch for class names in user blobs + deserialization error spikes

THREAD: #18 parser = runtime · #19 parser fetches · #20 parser
  BUILDS MACHINES out of input. Values are safe; CLASSES are code.
NEIGHBOURS: #21 = the general case (queues, native formats)
            #3 = level-1's other name · #9 = the unsigned-blob rule
```

---

### Follow-up — what RCE means (user's question, 2026-12-25)

**RCE = Remote Code Execution.** The attacker, from their own machine, gets the *server* to run commands/code of the attacker's choosing, with the server process's privileges. It is the top of the escalation ladder in this course: below it sit data attacks (read/steal/bend information — #1, #3, #16); at RCE the attacker stops asking the application questions and starts *operating the machine* — reading any file the process can read, taking its credentials and tokens (#10/#14 prizes, wholesale), pivoting deeper into the network (#8's internal world), or installing persistence. Lessons that end at RCE: #5 (command injection — directly), #18 (SSTI — via the object ladder), #20/#21 (deserialization — via gadget chains). When a CVE is rated critical, it is usually because it grants RCE.
