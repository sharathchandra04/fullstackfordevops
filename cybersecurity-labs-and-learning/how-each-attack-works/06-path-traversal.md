# Lesson 6 — Path Traversal / Directory Traversal

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
Not injection this time — no code is being parsed. The app intends to serve files from **one fixed folder**, and the attacker talks it into stepping **outside** that folder using the path itself.

Vulnerable pattern:
```python
# App intends: only files inside /var/www/files/
open("/var/www/files/" + user_input)
```
Normal input: `report.pdf` → opens `/var/www/files/report.pdf` ✔

**The trick — `../` means "go up one folder"**

Attacker input:
```
../../../../etc/passwd
```
The path the app builds, step by step:
```
/var/www/files/ + ../../../../etc/passwd
/var/www/files/ → /var/www/ → /var/ → / → then into /etc/passwd
```
Final file served: `/etc/passwd` — a file the app never meant to expose. Each `../` climbs one level; attackers just add more than needed (`../../../...`) because extra climbs above root are harmless — you can't go above `/`.

Same attack, other common targets:
```
../../config.py            app config — often holds DB passwords, secret keys
../../.env                 environment file — API keys, tokens
../../../etc/shadow        hashed passwords (needs the app to run as root — rare, but tried)
..\..\..\windows\win.ini   Windows version — backslashes, climbs the same way
```

**Bypasses — why simple filters fail**
Blocking the literal string `../` is the escaping mistake from SQLi all over again. The path gets *decoded/normalised after* your check:
```
..%2f              %2f is an encoded "/"     → becomes ../ after decoding
%2e%2e%2f          encoded dots and slash    → ../
....//             remove "../" once and what's left is still ../
..%252f            double-encoded — decoded twice by different layers → ../
```
Whatever layer finally opens the file sees a clean `../`, even though your filter never did.

**How it's found**
Any parameter that names a file is a suspect: `?file=`, `?page=`, `?download=`, `?template=`, `?lang=` (language files are a classic). The probe is just `../` repeated, watching for a known file's contents — `/etc/passwd` is the favourite proof because it's world-readable on Linux and its format (`root:x:0:0:...`) is unmistakable.

**Impact**
Usually **read-only** — but what you can read is devastating: application source code (which reveals more bugs), config and `.env` files (which hand over database credentials and cloud keys — often total compromise from there), other users' uploaded files, SSH keys. It pairs with #7 File Inclusion, where the traversed-to file doesn't just get *read*, it gets *executed*.

**The fix — three layers, first one is the real one**

**1. Don't let user input be a path at all (best).** Give files IDs and map them server-side:
```python
FILES = {1: "report.pdf", 2: "invoice.pdf"}   # user sends only the number
open("/var/www/files/" + FILES[user_id])
```
The user never supplies a single character of the actual path — there's nothing to traverse with. This is the prepared-statement move again: data selects from a fixed set, it never *becomes* the structure.

**2. If a filename must come from the user: canonicalise, then check the prefix.** Resolve the *final, absolute* path — after all decoding and `../` collapsing — and verify it still starts with your base folder:
```python
path = os.path.realpath(os.path.join(BASE_DIR, user_input))
if not path.startswith(BASE_DIR):   # resolved path escaped — reject
    raise Forbidden
```
Checking the *resolved* path is what defeats the encoding tricks: by this point every `%2e%2e%2f` has already become real `../` and been collapsed, so you're judging the path the OS will actually use.

**3. Containment as backup:** run the app as a low-privilege user that can't read `/etc/shadow` or other apps' configs anyway, and keep secrets out of files reachable near the served folder.

One-line memory hook: **SQLi = data becomes SQL, command injection = data becomes a shell command, path traversal = data becomes a location outside the sandbox you built for it.** The defence is the same instinct every time — the user supplies a *value*, never the *structure*.

---

## Memory Map — #6 Path Traversal (tiny)

```
#6 PATH TRAVERSAL — user input becomes a FILE PATH that escapes its folder
  payload: ../ repeated — climbs out of the served directory
           /files/report.pdf → /files/../../etc/passwd
  bypasses: URL-encoding (%2e%2e%2f) · double-encoding · ....//
  READS files — never runs them (that's #7 Inclusion)
  FIX: best — don't take paths at all: ID → server-side map of files
       else — canonicalise the path, THEN check it still starts
              with the allowed folder (check the RESOLVED path)
  thread: check the thing actually used, at the moment it's used
```
