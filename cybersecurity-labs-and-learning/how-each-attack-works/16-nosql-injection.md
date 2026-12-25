# Lesson 16 — NoSQL Injection

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**Back to the injection family — same disease, new organ**
Lesson #1's root cause was never really about SQL. It was: **user data crosses a boundary and gets parsed as structure/code by the thing on the other side.** NoSQL injection is the proof. Swap the relational database for MongoDB, change nothing about the developer's habits, and the same bug reappears — wearing JSON instead of SQL syntax.

**The setup: queries are objects now**
A typical Node/Mongo login does something like:
```js
db.users.findOne({ username: req.body.username, password: req.body.password })
```
The developer thinks of `username` and `password` as *strings*. But in a JSON world, the request body can supply **objects** — and MongoDB queries are objects whose keys can be **operators**:

```json
POST /login
{ "username": "admin", "password": { "$ne": null } }
```
The query the database actually runs becomes: *find the user `admin` whose password is **not equal to null*** — i.e., any admin whose password exists. No password knowledge needed; the attacker didn't break the comparison, they **replaced the value with a comparison**. That is the whole attack in one payload: the data stopped being data and became query logic.

**The operator toolbox (what an object can smuggle in)**
- `$ne` (not equal) — `{"$ne": null}` matches everything that exists; the classic login bypass above.
- `$gt` (greater than) — `{"$gt": ""}` matches any non-empty string; same bypass, different door.
- `$regex` — `{"$regex": "^a"}` asks the database to test guesses: *does the password start with "a"?* Iterate character by character (`^ab`, `^abc`…) and the database becomes an oracle that spells out the real password one letter at a time — the blind-extraction idea from #1, reborn as an operator.
- `$where` — the deepest cut: in older/looser setups this key carries actual **JavaScript** the server executes — data literally becoming code, the injection family's purest form.
- Array and type tricks — supplying `["a","b"]` or numbers where strings are expected, bending matching logic in frameworks that pass body objects straight into queries.

**Why it happens — the JSON-era version of string concatenation**
In #1 the sin was gluing strings into SQL. Here there is no string and no gluing: the sin is **passing an unvalidated request object into a query position**. Frameworks make it one careless line — the body *is* JSON, the query *is* JSON, they look identical, and the hand-off feels harmless. The boundary didn't disappear; it became invisible. (Server-side JavaScript evaluation via `$where`, and string-built queries like `"... where name == '" + input + "'"` inside Mongo shell-style queries, reproduce the original SQLi shape too — both doors exist.)

**Impact**
Authentication bypass (log in as admin with no password), data extraction via regex-oracle attacks, and — where `$where` or string queries are in play — full query manipulation up to data theft and deletion, same blast radius as #1.

**The fix — the #1 fix, translated**
Prepared statements separated *structure* from *data* by sending data out-of-band. The NoSQL translation is: **guarantee the value is the type you think it is before it reaches the query.**
1. **Cast/validate every input to a plain string** (or the expected scalar type) before using it in a query. If `password` isn't a string, reject the request — an object in a string's seat is the attack, full stop. Schema validation on the request body does this systematically.
2. **Sanitise keys**: strip/reject keys beginning with `$` or containing `.` in user-supplied objects (libraries like `mongo-sanitize` exist for exactly this) — defence in depth behind #1, not instead of it.
3. **Never build queries by string concatenation** in any dialect, and **disable server-side JS** (`$where`) unless truly needed.
4. **Least privilege** on the database account and the usual monitoring — the containment layer, as always.

Notice what did *not* change from Lesson 1: allowlists and type checks beat blocklists, the database faithfully executes whatever structure it is handed, and the developer's mental model ("it's just a string") is the vulnerability. **The syntax changed; the boundary didn't.**

Next is **#17 — LDAP Injection**: the third sibling — same disease again, this time in the directory service that answers "who is this user and what may they touch?"

---

## Memory Map — #16 NoSQL Injection (tiny)

```
#16 NoSQL INJECTION — #1's disease in a JSON database (MongoDB)
  setup: query is an OBJECT · login takes req.body straight in:
         findOne({ username: body.username, password: body.password })
  payload: password stops being a STRING, becomes an OPERATOR OBJECT
         { "username": "admin", "password": { "$ne": null } }
         → "admin whose password is NOT null" → logged in, no password

OPERATORS = the smuggled logic
  $ne .... not-equal → matches everything (classic bypass)
  $gt .... { "$gt": "" } matches any non-empty value
  $regex . oracle: "^a", "^ab", "^abc"… spells the password out
           letter by letter (blind extraction, #1 reborn)
  $where . actual JavaScript executed server-side — purest injection

WHY: no string-gluing here — the sin is passing an UNVALIDATED
  OBJECT into a query position. Body is JSON, query is JSON,
  so the boundary became INVISIBLE.

FIX (= #1 translated: keep data from becoming structure)
  CAST/VALIDATE: value must be a plain string — object in a
    string's seat = reject (schema validation does it wholesale)
  sanitise keys starting with $ or containing . (defence in depth)
  never string-build queries in any dialect · disable $where
  least-privilege DB account (containment, as always)

THREAD: syntax changed (SQL → JSON operators); the BOUNDARY didn't.
  The developer's model ("it's just a string") IS the vulnerability.
NEIGHBOURS: #1 SQLi (strings) · #17 LDAPi (directory filters)
```
