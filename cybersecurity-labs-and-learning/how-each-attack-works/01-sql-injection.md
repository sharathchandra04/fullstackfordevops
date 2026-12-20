# Lesson 1 — SQL Injection

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
A flaw where user input is pasted directly into a SQL query, so the database treats the attacker's *data* as *code*. The query's logic changes.

Vulnerable, in one line:
```sql
SELECT * FROM users WHERE username = '$input' AND password = '$pw'
```
The root cause is not "bad input" — it's building queries by string concatenation instead of separating code from data.

**How people do it**
1. **Find an input** that reaches a query — login form, search box, URL parameter, ID field.
2. **Test with a `'`** — if the page errors, hangs, or behaves differently, the input is probably reaching SQL unsanitised.
3. **Change the logic** — the classic login bypass:
   ```
   admin' OR '1'='1 --
   ```
   The query becomes "username is admin OR true" — the password check is commented out, and it logs in as admin.
4. **Extract data, if they go further** — `UNION SELECT` tacks a second query onto the first, so results from other tables (usernames, password hashes) come back in the normal page output. First they count columns with `ORDER BY` until it breaks.
5. **Blind version** — when no data is shown, they ask the database yes/no questions (`AND '1'='1` vs `AND '1'='2`) and read the answer from page differences or response timing, extracting data one bit at a time. Slow, but it works.
6. **Automated** — in a lab, tools like sqlmap do steps 2–5 automatically against the target you give it.

**Impact**
Bypass authentication, read/modify/delete the whole database, sometimes escalate to running OS commands — all through a normal input field.

### Whole malicious queries

In every case there are 3 things: the code's template, the attacker's input, and the **final query that actually runs**.

**1. Login bypass**

Code builds this by joining strings:
```sql
SELECT * FROM users WHERE username = '<INPUT>' AND password = '<INPUT>'
```

Attacker types as username: `admin' OR '1'='1 -- ` and any password.

**Final query the database runs:**
```sql
SELECT * FROM users WHERE username = 'admin' OR '1'='1 -- ' AND password = 'anything'
```
Everything after `--` is a comment, so the password check is gone. `'1'='1'` is always true, so the first user row — admin — comes back. Logged in, no password.

**2. UNION extraction — reading other tables**

A product search normally runs:
```sql
SELECT name, price FROM products WHERE category = '<INPUT>'
```

Attacker input: `' UNION SELECT username, password FROM users -- `

**Final query:**
```sql
SELECT name, price FROM products WHERE category = '' 
UNION SELECT username, password FROM users -- '
```
Two queries glued into one result set. The page that was supposed to show product names and prices now shows usernames in the "name" column and password hashes in the "price" column. This is why the attacker first counts columns with `ORDER BY 1, 2, 3...` until it errors — a UNION only works if both sides have the **same number of columns**.

**3. Blind — asking yes/no questions**

No data is displayed, so they make the *page behaviour* answer:
```sql
SELECT * FROM products WHERE id = 1 AND SUBSTRING((SELECT password FROM users WHERE username='admin'),1,1) = 'a'
```
If the page loads normally, the first character of admin's password **is** `a`. If it's empty/different, try `b`, `c`... One character at a time, thousands of requests — this is what sqlmap automates in a lab.

**4. Destruction — the one that often *doesn't* work**

```sql
SELECT * FROM products WHERE id = 1; DROP TABLE users; -- 
```
This needs "stacked queries" — most modern database drivers refuse to run two statements in one call, so this usually fails. The realistic damage is reading and modifying data through the one query you're given, not DROP TABLE movie-style.

### Prepared statements — what "structure sent separately" actually means

With string joining, there is **one trip** to the database, carrying **one mixed string**. The database receives it and has to parse the whole thing fresh — it cannot tell which parts the programmer wrote and which parts the user typed. That's the entire vulnerability.

A prepared statement makes it **two trips, with two different kinds of thing:**

**Trip 1 — Prepare (structure only, no data):**
```sql
SELECT * FROM users WHERE username = ? AND password = ?
```
The database parses this *now*, builds the query plan, and locks it: "a SELECT, on users, with exactly two filters." The `?` are placeholders — slots for values, **not** slots for code. This plan cannot change afterwards.

**Trip 2 — Execute (data only, no structure):**
The driver sends the two values separately, tagged as pure data: username = `admin' OR '1'='1 -- `, password = `anything`.

The database drops them into the slots **without re-parsing them**. That attack string is compared, character by character, against usernames in the table. No user has that literal name, so: 0 rows, login fails. The quote, the OR, the `--` are just letters inside a value — like searching for a book literally titled "SQL" doesn't run SQL.

In code — Python:
```python
# Vulnerable: you build the query text
query = "SELECT * FROM users WHERE username = '" + username + "'"

# Fixed: template with ?, values passed separately
cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
```
Java is the same idea: `PreparedStatement` with `setString(1, username)`.

**Why not just escape the quotes?** Because escaping is you trying to guess every trick — encodings, backslashes, database-specific quirks — and getting it right in every query forever. A prepared statement doesn't sanitise the input at all; it makes the input *incapable* of being code, by design. That's why it's the fix and escaping isn't.

---

## Memory Map — #1 SQL Injection (tiny)

```
#1 SQL INJECTION — user data becomes SQL CODE in the database
  cause: string concatenation .. "...WHERE name='" + input + "'"
  payloads: ' OR '1'='1 -- ... login bypass (always-true condition)
            UNION SELECT ...... match column count, pull other tables
            blind ............. true/false answers leak data one bit at a time
  FIX: PREPARED STATEMENTS — structure locked with ? FIRST,
       data sent separately, NEVER re-parsed as SQL
       (escaping is fragile; the separation is the real fix)
  thread: user supplies a VALUE, never the STRUCTURE
```
