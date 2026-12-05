# Setting up Panda

This guide takes you from an empty machine to a running Panda
server, step by step. No prior setup experience assumed. Two
ways to run Panda are covered: **directly with Python**
(recommended for learning — you can read and edit the code
while it runs) and **with Docker** (recommended if you just
want it running).

## What you need

- **Python 3.10 or newer** — check with `python3 --version`
  (on Windows, `python --version`). If you don't have it,
  install it from [python.org](https://www.python.org/downloads/)
  — on Windows, tick "Add python.exe to PATH" during install.
- **Git** — check with `git --version`.
- A **terminal**: Terminal on macOS/Linux, PowerShell or
  Windows Terminal on Windows, or WSL (Windows Subsystem for
  Linux) if you use it.
- Optional, for the exercises: **curl** (built into macOS,
  Linux, and modern Windows) and **Postman**
  ([postman.com](https://www.postman.com/downloads/)).
- Optional, for the Docker path: **Docker Desktop** or Docker
  Engine.

Panda needs **no environment variables, no API keys, and no
database**. Every setting is a plain constant in
`app/config.py` — open that file and you can see all of them.

## Step 1 — Get the code

```bash
git clone https://github.com/sharathchandra04/fullstackfordevops.git
cd fullstackfordevops/services/panda
```

You are now in the Panda service folder. Everything below
happens here.

## Step 2 — Create a virtual environment

A virtual environment (venv) is a private Python folder for
this project, so Panda's packages don't mix with your system's
Python. Create it once:

```bash
python3 -m venv venv        # Windows: python -m venv venv
```

Then activate it — do this in every new terminal before
running Panda:

```bash
# macOS / Linux / WSL
source venv/bin/activate

# Windows PowerShell
venv\Scripts\Activate.ps1

# Windows Command Prompt
venv\Scripts\activate.bat
```

Your prompt now shows `(venv)`. To leave the venv later, run
`deactivate`.

> **Windows PowerShell error about scripts being disabled?**
> Run this once, then try activating again:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Step 3 — Install the dependencies

```bash
pip install -r requirements.txt
```

This installs Flask (the web framework) and gunicorn (the
production server used by Docker). That's the whole list —
Panda is deliberately small.

## Step 4 — Run Panda

```bash
python wsgi.py
```

You should see Flask's startup banner ending with
`Running on http://127.0.0.1:5000`. Panda is now listening on
port 5000. Leave this terminal open — closing it stops the
server. Press **Ctrl+C** to stop Panda when you're done.

## Step 5 — Verify it works

In a **second** terminal (or your browser), call the first
API:

```bash
curl http://localhost:5000/public-api
```

Expected answer:

```json
{"authentication_required":false,"endpoint":"/public-api","message":"Hi, I'm a public API. You can call me without any authentication.","service":"panda"}
```

Or open `http://localhost:5000/public-api` in your browser —
you should see the same JSON. If you do, your setup is
complete. 🎉

## Step 6 — Run the tests (optional but recommended)

Panda ships with 71 automated tests covering every API. Run
them to prove your copy of the code is healthy:

```bash
pip install pytest        # one-time: the test runner
python -m pytest tests -q
```

Expected: `71 passed`. If a test fails on a fresh clone,
something in your environment differs — the failure message
names the API and the expectation.

## The Docker way (alternative to Steps 2–4)

If you have Docker, you can skip the venv entirely:

```bash
docker build -t panda .
docker run --rm -p 5000:5000 panda
```

Then verify with the same `curl http://localhost:5000/public-api`
from Step 5. Stop it with Ctrl+C. Inside the container Panda
runs under gunicorn as a non-root user — the same shape it
would have in production.

## What you will see while it runs

- `cookie_sessions.txt` and `token_sessions.txt` appear in
  this folder when you use the session APIs (Exercises 7–12).
  They are Panda's runtime storage — open them and watch your
  sessions being written. They are git-ignored; deleting them
  just clears all sessions.
- `userdatabase.txt` is the pre-populated user database for
  the login APIs (Exercises 13–14). Edit it to add your own
  demo users — Panda reads it fresh on every request.
- Every request is logged in the terminal where Panda runs.
  That log is a learning tool: Exercises 11–12 use it to show
  what each transport leaks.

## Change a setting

All settings live in `app/config.py` as plain constants —
open the file and read it. For example, to run on a different
port, change `PORT = 5000` to `PORT = 8000` and restart
Panda. To make JWTs live longer, change
`JWT_LIFETIME_SECONDS = 180`. No environment variables, no
hidden configuration: what you read is what runs.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python: command not found` | Use `python3` instead (macOS/Linux), or install Python and tick "Add to PATH" (Windows). |
| `ModuleNotFoundError: No module named 'flask'` | Your venv isn't active. Run the activate command from Step 2, then `pip install -r requirements.txt` again. |
| `Address already in use` / port 5000 busy | Another Panda (or another app) is using port 5000. Stop it, or change `PORT` in `app/config.py`. |
| Browser shows "connection refused" | Panda isn't running. Check the terminal from Step 4 is still open and shows no errors. |
| PowerShell won't activate the venv | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again. |
| Tests fail with import errors | Run them from inside `services/panda` with the venv active: `python -m pytest tests -q`. |

## Next steps

- **Learn by doing:** start with
  [`exercises/README.md`](exercises/README.md) — 14 hands-on
  exercises, one per API. After those, the
  [`exercises-advanced/`](exercises-advanced/) folder goes
  deeper.
- **Understand the code:** [`docs/code-flow.txt`](docs/code-flow.txt)
  explains every file and function and how they fit together.
- **See all the APIs:** the table in [`README.md`](README.md)
  lists every route with a one-line description.
