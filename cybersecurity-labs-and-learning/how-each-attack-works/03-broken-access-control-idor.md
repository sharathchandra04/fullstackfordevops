# Lesson 3 — Broken Access Control / IDOR

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
No injection here — nothing becomes code. The flaw is a **missing check**.

The server checks *who you are* (authentication) but not *whether this thing belongs to you* (authorisation).

- **Broken Access Control** = the general category: users can act outside their permission — view, edit, delete, or use functions they shouldn't.
- **IDOR** = Insecure Direct Object Reference, the most common form: the app puts a direct ID in the URL/request, and changing that ID gives you someone else's object.

**How people do it — the whole attack is changing one number**

You're logged in as user 1001. Your invoice:
```
GET /invoices/1001
```
You change it by hand:
```
GET /invoices/1002
```
And you get **another customer's invoice** — name, address, amounts.

The server's logic was, in effect:
```python
# Vulnerable: logged in? yes. Then serve whatever ID was asked for.
invoice = db.get_invoice(request.id)
return invoice
```
It never asked: *does invoice 1002 belong to the logged-in user?*

Other shapes of the same flaw:
```
/download?file=report-4821.pdf      → change to report-4822.pdf
/api/users/57/profile   (PUT)       → change 57 to 58, edit someone else's profile
GET /admin/deleteUser?id=57         → a normal user calling an admin-only function directly
```

**Two directions**
- **Horizontal** — same level, other person: user → another user's data. This is IDOR above.
- **Vertical** — upward: normal user → admin function, just by knowing/guessing the URL, because the server only hid the button in the UI instead of checking the role on the server. Hiding a link is not access control.

**How it's found**
Log in, use the app normally, note every ID in URLs, request bodies, and API calls. Then replay those requests with a neighbouring ID — 1002, 1000, someone else's — while still logged in as yourself. If it works, it's IDOR. Attackers automate this and walk 1001, 1002, 1003... harvesting the whole database one legitimate-looking request at a time. No payload, no error, nothing suspicious in the logs except the pattern.

**Impact**
Mass data exposure — invoices, medical records, private files, account takeover if the object is a password-reset or profile — and it's OWASP's #1 category in recent Top 10 lists, above injection, because it's everywhere in APIs.

**The fix — check ownership on the server, on every request**
```python
# Fixed: the object must belong to the caller
invoice = db.get_invoice(request.id)
if invoice.owner_id != current_user.id:
    return 403 Forbidden
return invoice
```
Three rules that cover it:
1. **Authorise every request on the server** — not in the UI, not by hiding IDs. If the check isn't in the backend code path, it doesn't exist.
2. **Deny by default** — a function or object is off-limits unless a rule explicitly allows that user/role.
3. **Check the role for functions, the owner for objects** — admin endpoints verify `is_admin`, object endpoints verify ownership.

**What is *not* a fix:** using random UUIDs instead of 1001, 1002. That makes IDs hard to *guess* — and it's good practice — but if a UUID leaks anywhere, there's still no check behind it. Obscurity slows the attack; authorisation stops it. Same lesson as before, in a new form: escaping/guessing games lose, a structural check wins.

Pattern so far: SQLi and XSS were *data parsed as code*. IDOR is different — the code runs exactly as written, it just never asked the one question that mattered.

---

## Memory Map — #3 Broken Access Control / IDOR (tiny)

```
#3 IDOR — the code works fine; the AUTHORISATION question was never asked
  shape: change an ID in the request → get someone else's object
         /invoice/1042 → /invoice/1043
  HORIZONTAL: same level, other user · VERTICAL: lower role → admin action
  FIX: server-side OWNERSHIP/ROLE check on EVERY request, deny by default
       "is THIS user allowed THIS object?" — checked server-side, always
  NOT a fix: UUIDs / hidden URLs = obscurity, the check is still missing
  thread: injection corrupts the question · IDOR never asks it
```
