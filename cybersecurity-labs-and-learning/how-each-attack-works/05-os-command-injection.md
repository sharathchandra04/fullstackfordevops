# Lesson 5 — OS Command Injection

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

---

**What it is**
Back to injection, third boundary. SQLi: data became SQL in the *database*. XSS: data became JavaScript in the *browser*. This time: data becomes a **command in the operating system shell** on the server.

It happens when an app runs a system command using user input joined into a string:
```python
os.system("ping -c 1 " + user_input)   # a "ping this host" feature
```
The shell can't tell which part the programmer wrote and which part you typed. It just runs the whole line.

**How people do it — the shell separators are the whole trick**

Normal input: `127.0.0.1`
Final command that runs:
```bash
ping -c 1 127.0.0.1
```

Attacker input: `127.0.0.1; cat /etc/passwd`
**Final command:**
```bash
ping -c 1 127.0.0.1; cat /etc/passwd
```
The `;` means "first command finished, run a second one." The server pings, then prints its password file into the response.

The separator family — all do the same job in different situations:
```
; cat /etc/passwd        run after, whatever happened
&& cat /etc/passwd       run only if the first command succeeded
|| cat /etc/passwd       run only if the first command failed
| cat /etc/passwd        pipe the first command's output into a second command
`cat /etc/passwd`        backticks: run this first, insert its output
$(cat /etc/passwd)       same as backticks, modern form
%0a cat /etc/passwd      a newline in the input — a new line is a new command
```

So the classic probe for a filename field:
```
Input:  report.pdf; id
Runs:   ls report.pdf; id     → output includes "uid=33(www-data)" — proof it executed
```
Once `id` runs, anything the web-server user can do, the attacker can do: `whoami`, read config files and secrets, download a script from their server and run it, or get an interactive session on the server. At that point it's not a web bug anymore — it's **remote code execution (RCE)**, the most severe class in this whole list. That's why command injection ranks above many flashier bugs.

**Blind version**
If command output isn't shown on the page, they prove it with time or with a callback:
```
127.0.0.1; sleep 10
```
Page takes 10 extra seconds → the command ran. Or a request to an attacker-controlled server — if their server logs a hit, it ran.

**Where it hides in real code**
Any feature that shells out: ping/traceroute tools, image converters (`convert`), PDF generators, `ffmpeg` for uploads, unzip, backup scripts, git operations, DNS lookups. The input is often a filename, not an obvious "command" field — that's what makes it easy to miss in review.

**The fix — same pattern, third time: separate code from data**

**1. Don't use a shell at all (the real fix).** Call the program directly with the arguments as a **list**, never as one joined string:
```python
# Vulnerable: one string, parsed by a shell
os.system("ping -c 1 " + host)

# Fixed: program + argument list, no shell involved
subprocess.run(["ping", "-c", "1", host], shell=False)
```
With `shell=False`, the input `127.0.0.1; cat /etc/passwd` is passed as **one single argument** — a (nonsense) hostname to ping. The `;` is never interpreted, because there is no shell there to interpret it. It's the prepared-statement idea again: the command is fixed in advance, the data can only ever fill a value slot.

**2. Avoid the command entirely if a library exists** — use your language's DNS, image, or archive library instead of shelling out to `nslookup`, `convert`, `unzip`.

**3. If a shell is truly unavoidable:** strict **allowlist** validation — e.g. input must match `^[a-z0-9.-]+$` for a hostname — plus run the app as a low-privilege user, so even a successful injection lands in a small box. Blocklists of `; & | $` fail the same way SQL escaping did: encodings and shell quirks always leave a gap.

Notice the thread through #1, #2, and #5: **every injection is one bug** — untrusted data crossing into an interpreter that parses it as code. Database, browser, shell. Change the interpreter, the payload syntax changes, the fix principle doesn't: *never build the code string out of user data; pass data through a channel that can't become code.*

### Follow-up — how a reverse shell works, conceptually

A "shell" gives the attacker an interactive command prompt *on the server*: type a command, see the output, type the next one. A single injection is one-shot — one command, one output. A shell turns it into a full session.

**Why "reverse"? The connection direction is flipped.** A normal (bind) shell would have the compromised server open a port and *wait* for the attacker to connect in. That usually fails — firewalls block unsolicited *inbound* connections, and the server is often behind NAT with no reachable port. So the direction is flipped:

1. **Attacker listens first** — on their own machine (in the lab, a second VM on the isolated network), a *listener* program sits on a port waiting for a connection.
2. **The injection makes the server call home** — through the command injection flaw, one command runs on the server whose job is: open a network connection *out* to the attacker's listener, and attach a shell to that connection.
3. **The server connects outbound** — firewalls are usually strict about inbound traffic but permissive about **outbound** traffic (servers are expected to fetch updates, call APIs, resolve DNS), so the connection goes out.
4. **The shell's input/output are rewired onto the socket** — the shell doesn't read from a keyboard or write to a screen on the server; it reads from and writes to the *connection*.
5. **The attacker's listener receives a prompt** — commands typed there travel down the socket, the shell on the server executes them, output travels back. Interactive control, with the privileges of whatever account the web app runs as.

**Why it's such an escalation:** one injected command becomes persistent, interactive access. The attacker can explore the filesystem, read config/secrets, look for credentials, and attack other internal machines the server can reach — the server becomes a foothold *inside* the network perimeter. If the app runs as root, the shell is root.

**How defenders catch / stop it:**
- **Egress filtering:** a web server has no business opening raw connections to arbitrary addresses on odd ports. Block outbound except to known destinations, and the "call home" dies.
- **Detection:** a web-server process spawning a shell (`bash`/`sh`) is almost never legitimate — process monitoring flags exactly that parent-child relationship. Outbound connections from the app to unusual ports/IPs are the network-side signal.
- **Containment:** run the app as a low-privilege user in a container with a read-only filesystem and no unnecessary tools. A shell that lands as a powerless user, with nowhere to write, often goes nowhere.
- And the root fix stays the same: no command injection, no first command, no reverse shell.

In the labs this is only ever done between two of your own VMs on the host-only lab network — never against a machine you don't own.

---

## Memory Map — #5 OS Command Injection (tiny)

```
#5 COMMAND INJECTION — user data becomes a SHELL command
  cause: input glued into a command string a shell interprets
  separators that break out: ;  &&  ||  |  `...`  $(...)  newline
  impact: run anything the app account can — read files, open connections
  FIX: call the program with an ARGUMENT LIST, NO SHELL
       subprocess.run([...], shell=False) — input stays data, never syntax
       + allowlist the allowed values · run with least privilege
  containment idea: EGRESS filtering — even a hijacked server
       shouldn't reach arbitrary outbound destinations
  thread: injection family — SQLi→DB · XSS→browser · this→shell
```
