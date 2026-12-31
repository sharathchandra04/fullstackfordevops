# Panda Server on EC2 - Complete Setup and Testing Guide

This guide takes you from zero to a running Panda server on an AWS EC2 Ubuntu instance, and then shows you how to test all 17 Panda APIs in two ways: with the web test page in your browser, and with Postman. Every step is in order, and every command is explained. No step is skipped, so a complete beginner can follow it.

## What we will do, in order

1. Create an Ubuntu EC2 instance on AWS, with the right security group settings.

2. Connect to the instance from the browser, using EC2 Instance Connect.

3. Install everything the server needs, clone the Panda code, and start the server.

4. Open port 5000 in the security group, so your own computer can reach the server.

5. Open the web test page from your local browser and run the API tasks there.

6. Test the same APIs from Postman, including the cookie and session APIs.

## Before you start - what you need

- An AWS account (sign up at aws.amazon.com).

- A web browser (Chrome is used in this guide).

- Postman installed on your computer (free from postman.com) - needed in Part G.

- No coding knowledge. You only copy commands and follow the steps.

## PART A - Create the EC2 instance

### Step A1 - Open the EC2 dashboard

Sign in to the AWS Console at aws.amazon.com. In the search box at the top, type EC2 and open the EC2 Dashboard. Check the region name at the top right (for example N. Virginia) - your instance will live in that region, so remember it. If you lose the instance later, you are probably looking at the wrong region.

### Step A2 - Start creating the instance

Click the orange Launch instance button.

### Step A3 - Name the instance

In the Name field, type: panda-server. The name is only a label for you, but a clear name makes the instance easy to find in the list later.

### Step A4 - Choose the operating system image (AMI)

Under Application and OS Images (Amazon Machine Image), click Ubuntu, and select Ubuntu Server 24.04 LTS. An AMI is a ready-made disk image: it holds the operating system, already installed. We choose Ubuntu because all the commands in this guide are Ubuntu commands (the apt package manager), and Panda's own setup guide is written for Ubuntu. Make sure the architecture says 64-bit (x86).

### Step A5 - Choose the instance type

Select t2.micro or t3.micro. The instance type is the size of the machine: how many CPUs and how much memory it gets. These small types are more than enough for the Panda learning server, and t2.micro is free-tier eligible.

### Step A6 - Create a key pair

Under Key pair (login), click Create new key pair. Name it panda-key, keep Type as RSA and format as .pem, and click Create key pair. A file named panda-key.pem will download - keep it somewhere safe and never share it.

What is this file? It is the key half of a key pair. The public half stays on the server, and anyone who has your .pem file can log in as you with SSH from a terminal. In this guide we connect with EC2 Instance Connect (Part B), which does not need this file - but creating it now is the standard habit, and you will need it if you ever connect with SSH directly.

### Step A7 - Network settings: the security group

This is the most important part of the creation, so read it slowly.

A security group is a virtual firewall that sits in front of your instance. It is a list of inbound rules. Each rule says: traffic arriving on this port, from these addresses, is allowed in. Everything that matches no rule is blocked. Outbound traffic (the server going out to the internet, for example to download software) is allowed by default.

Under Network settings, choose Create security group. Give it a name like panda-sg. Now set the first rule:

- Type: SSH

- Port: 22 (this fills in automatically when you choose SSH)

- Source: Anywhere-IPv4 (0.0.0.0/0)

Port 22 is the door used for remote login (SSH). EC2 Instance Connect also comes in through this door, so this rule must exist before you can connect at all. The source says who may knock on the door: Anywhere (0.0.0.0/0) means any address on the internet. The safer choice is My IP, which allows only your current internet address - use it if you know it, but remember your home IP can change, and then you must edit the rule. For this learning server we use Anywhere, and Part E explains the risk honestly.

We do NOT open the Panda port yet. We add port 5000 in Part E, after the server is running, so that you can see exactly what each open door is for.

### Step A8 - Storage

Leave Configure storage at 8 GiB, gp3. That is the instance's disk. 8 GiB is plenty for this project.

### Step A9 - Launch

Check the Summary box on the right and click Launch instance. Then go to Instances in the left menu. Wait one to two minutes until Instance state says Running and Status check says 2/2 checks passed.

### Step A10 - Note the public address

Click your instance and look at the Details tab: Public IPv4 address (something like 54.123.45.67). Write it down. This is the address your browser and Postman will call. Remember: if you stop and start the instance later, AWS usually gives it a new public address - check it again after every restart.

## PART B - Connect to the instance (EC2 Instance Connect)

There are several ways to enter an EC2 instance. The easiest needs no software and no key file: AWS itself opens a terminal in your browser. The feature's real name is EC2 Instance Connect.

B1. In the EC2 console, open Instances and tick the checkbox next to panda-server.

B2. Click the Connect button at the top.

B3. Choose the EC2 Instance Connect tab.

B4. The Username field should say ubuntu. That is the standard user on Ubuntu images.

B5. Click Connect. A new browser tab opens with a black terminal.

B6. You know it worked when you see a prompt like this:

```
ubuntu@ip-172-31-20-15:~$
```

From now on, every command you type in that terminal runs on the EC2 machine, not on your own computer. When this guide says 'on the server', it means in this terminal (or in the services/panda folder on that machine).

## PART C - Prepare the server (every command explained)

Panda needs Python and Git. A fresh Ubuntu has some of this already and some of it missing, so we first update the system, then check, then install everything in one command - nothing can be missing after that.

### Step C1 - Refresh the software list

```
sudo apt update
```

What this does: apt is Ubuntu's package manager - the tool that installs software. update makes it download the newest list of available software and versions, so later installs get current packages. sudo means 'run this as the administrator' - changing the system needs that power, and apt will ask for no password here because the ubuntu user is allowed to use sudo directly.

### Step C2 - Install the waiting updates

```
sudo apt upgrade -y
```

What this does: installs the newer versions of everything already on the machine (security fixes included). The -y means 'answer yes to every question', so the command runs to the end without stopping to ask. This can take two or three minutes.

### Step C3 - Check what is already present

```
python3 --version
git --version
pip3 --version
```

Each line asks a tool to print its version. If a version number prints, the tool exists. If you see 'command not found', that tool is missing. On a fresh Ubuntu, python3 is usually present, but pip, venv support and git are often missing. Do not worry - the next step installs all of them at once.

### Step C4 - Install everything Panda needs

```
sudo apt install -y git python3 python3-pip python3-venv curl
```

What each package is for:

- git - downloads the project code from GitHub (Part D).

- python3 - the language Panda is written in; the server itself runs on it.

- python3-pip - pip installs Python libraries (Flask, in our case).

- python3-venv - lets Python create virtual environments. This one is missing on most fresh Ubuntu systems and causes the classic 'ensurepip is not available' error if skipped.

- curl - a small tool to call APIs from the terminal; we use it for the first server test.

If a package is already installed, apt simply skips it - running this command is safe either way. Afterwards, repeat the three --version checks from Step C3 and confirm all three print versions now.

## PART D - Clone the code and run the Panda server

### Step D1 - Download the project (clone)

```
git clone https://github.com/sharathchandra04/fullstackfordevops.git
```

What this does: git copies the whole project from GitHub onto this machine. This copying is called cloning. A new folder named fullstackfordevops appears in your home folder, with the complete code inside.

### Step D2 - Go into the Panda folder

```
cd fullstackfordevops/services/panda
```

cd means change directory - walk into that folder. All Panda work happens inside services/panda: the server code, its data files, and the session files the APIs create are all here.

### Step D3 - Look at the files

```
ls
```

ls lists the folder. You should see wsgi.py (the file that starts the server), requirements.txt (the list of Python libraries Panda needs), the app folder (the code), data.txt and userdatabase.txt (data files some APIs use), and the web-test folder (the practice pages from Part F).

### Step D4 - Create the virtual environment

```
python3 -m venv venv
```

What this does: it creates a virtual environment - a private box named venv, inside this folder, where this project's Python libraries will live. Libraries inside the box cannot clash with libraries of other projects or with the system's Python. Professional Python work is always done this way.

### Step D5 - Activate the virtual environment

```
source venv/bin/activate
```

What this does: your terminal steps inside the box. The proof: your prompt now starts with (venv). While (venv) shows, python and pip mean the box's copies. Remember: every time you open a new terminal, you must cd into the Panda folder and run this command again before working.

### Step D6 - Install Panda's libraries

```
pip install -r requirements.txt
```

What this does: pip reads requirements.txt - the project's shopping list - and installs everything on it into the virtual environment. For Panda the list is short: Flask (the web framework the server is built with) and gunicorn (a production-style server runner, not needed in this guide but installed with the list). You can confirm with pip list - Flask should appear.

### Step D7 - Start the server

```
python wsgi.py
```

What this does: runs the Panda server. You will see lines like 'Running on all addresses (0.0.0.0)' and 'Running on http://127.0.0.1:5000'. The server is now listening on port 5000. Two things to understand: this terminal is now busy - it belongs to the server, so do not type commands in it; and if this terminal closes or you press Ctrl+C, the server stops.

### Step D8 - First test, on the server itself

Open a second EC2 Instance Connect tab (Part B again), and in it run:

```
curl http://localhost:5000/public-api
```

curl calls the API from the terminal. You should get this answer:

```
{
  "message": "Hi, I'm a public API. You can call me
              without any authentication.",
  "service": "panda",
  "endpoint": "/public-api",
  "authentication_required": false
}
```

This test matters: it proves the server itself is healthy, using the address localhost, which means 'this same machine'. If this works but your computer cannot reach the server later, the problem is never the server - it is the network door, which Part E fixes.

### Step D9 - Run the server in the background (recommended)

A server that dies when you close a terminal is annoying. Go back to the first terminal, press Ctrl+C to stop the server, and start it like this instead:

```
nohup python wsgi.py > panda.log 2>&1 &
```

What each part means: nohup = keep running even after I log out or close the terminal. python wsgi.py = the same server start as before. > panda.log = write the server's output into a file named panda.log instead of the screen. 2>&1 = send error messages into the same file too (errors are 'stream 2', normal output is 'stream 1'). & = run in the background, so the terminal stays free for your commands.

Check it is alive with cat panda.log (you should see the same 'Running on' lines) and repeat the curl test from Step D8. When you want to stop the server later, run:

```
pkill -f wsgi.py
```

## PART E - Open port 5000 in the security group

Right now the server runs, but only the server itself can talk to it. If you try from your own computer, the request will load forever and time out. Nothing is broken: the security group simply has no door for port 5000 yet, and traffic that matches no rule is silently dropped. Now we open that door.

E1. In the AWS Console, go to EC2, then Instances, and click your panda-server instance.

E2. Under the instance details, open the Security tab.

E3. Under Security groups you will see one name like sg-0abc123def - click it.

E4. Open the Inbound rules tab and click Edit inbound rules.

E5. Click Add rule and fill the new row: Type = Custom TCP, Port range = 5000, Source = Anywhere-IPv4 (0.0.0.0/0).

E6. Click Save rules. The change applies immediately - no restart needed.

Your security group now has exactly two inbound rules, and each exists for a clear reason:

- Port 22 (SSH), from Anywhere - the login door: EC2 Instance Connect and SSH come through it.

- Port 5000 (Custom TCP), from Anywhere - the Panda door: your browser and Postman reach the server through it.

A honest warning: Anywhere (0.0.0.0/0) means any computer on the internet can try these doors. For a short learning session with demo data, that is acceptable and it is what this guide uses. In real work you would set the source to My IP on both rules, and you would never leave a practice instance running - see Part I.

## PART F - Test with the web test page (your local browser)

Panda carries its own practice page: 17 tasks, one per API, each with a button. The server itself serves this page - that detail matters, as you will see in a moment.

F1. On your own computer, open the browser and go to:

```
http://<PUBLIC-IP>:5000/web-test
```

Replace <PUBLIC-IP> with the address you noted in Step A10. For the English version of the page, the address is http://<PUBLIC-IP>:5000/web-test/english.

F2. Look at the Base URL box at the top of the page: it has already filled itself with the server's address. That is because the page came from the server.

Why does this page work without errors? A browser page may only read answers from the same address it itself came from (the same-origin rule; breaking it causes the famous CORS errors). Because Panda serves the page, the page and the APIs live at one address, so every button works, every answer displays, and the cookies behave exactly as the lessons describe. This is also why opening the downloaded HTML file directly (a file:// address) fails with CORS errors - always open the page through the server.

F3. Do the tasks in order, 1 to 17. A few tasks depend on earlier ones: Task 8 needs Task 7's session, Task 14 needs Task 13's login, and so on.

F4. On each card, the JSON shown beside the button is the exact request the button sends - read it before you click. Inputs you type (data, tokens, passwords) update that JSON live.

F5. The page remembers two things for you: the UUID token from Task 10 is filled automatically into Tasks 11, 12 and 16, and the JWT from Task 13 into Tasks 14 and 17.

F6. After every task, follow its Verification list. The full detail is printed on the page itself; in short it is three places: the response on the page, the browser's Developer Tools (F12 - the Network tab for the call, its status and headers, and Application, then Storage, then Cookies for the stored cookies), and the server's files inside services/panda (cookie_sessions.txt, token_sessions.txt, userdatabase.txt, data.txt).

## PART G - Test with Postman (all 17 APIs)

### First, four things about Postman itself

Postman is a tool for calling APIs without a browser. Every request in this part follows the same rhythm: choose the method (GET, POST, ...), paste the URL, fill a body or headers only if the API needs them, click Send, and read the Status and the Body of the answer at the bottom. All URLs below start with http://<PUBLIC-IP>:5000 - use your instance's address from Step A10.

- JSON body: for requests that send JSON, open the Body tab, choose raw, set the format dropdown (it says Text at first) to JSON, and paste the JSON.

- Headers: for requests that carry a token in a header, open the Headers tab and add a row: Key = Authorization, Value = Bearer <token>.

- Cookies - the important one: Postman keeps a cookie jar, just like a browser. When a response sets a cookie, Postman saves it for that address and sends it automatically with later requests to the same address. To see what is saved, click Cookies (at the top right of the request tab) - a window lists the cookies per domain; your server's IP is the domain. You can also edit or delete a cookie there by hand, which Part G uses as a test.

- Sending a cookie by hand: if you ever want to prove that the cookie is the key, add a header row instead: Key = Cookie, Value = session_id=<your value>. Postman will send exactly that.

### Group 1 - The basics

API 1 - GET /public-api. No body, no headers, no login. Send it. Expect Status 200 and the public message JSON (the same answer as Step D8, now arriving over the internet).

API 2 - /echo (all methods). First send it as GET with a query added to the URL: /echo?animal=panda - the answer shows your method, your query values, your headers and your cookies, mirrored back. Then change the method to POST, add a JSON body {"message": "hello"} (Body, raw, JSON) and Send - the same JSON appears inside the answer's body field. Try PUT, PATCH and DELETE the same way; watch the method field change. Echo is a mirror: whatever you send, you can watch arriving.

### Group 2 - Cookies (the server remembers your browser)

For these four, keep Postman's Cookies window open and watch it after every Send - the cookie jar is where the proof lives.

API 3 - GET /cookies/counter. Send it three times. The answer's visits value climbs 1, 2, 3. In the Cookies window, find the visits cookie saved for your server's IP: its value matches the last answer, and its expiry is about 30 days from now. The server does not remember you - your own cookie tells it where you left off.

API 4 - GET /cookies/counter-expiring. Same idea, different cookie: visits_short. Its expiry is only 1 to 5 minutes away, and the exact lifetime is re-rolled on every call - send twice and compare the expiry and the max_age_seconds in the answer. Wait until it expires and send again: the count restarts at 1, because your side no longer sends any cookie.

API 5 - GET /cookies/ensure-preference. The first Send adds a cookie named preference with the value movie_gossip - check the jar. Send again: the answer says the cookie was already correct, so nothing changed. Now the real test: in the Cookies window, edit that cookie's value to anything else (for example sports), save, and Send again - the server notices the wrong value and sets it back to movie_gossip.

API 6 - GET /cookies/action?action=create. A brand-new cookie appears in the jar, with a random name starting with treat_. Then call GET /cookies/action?action=delete: one of your cookies is chosen at random and deleted - compare the jar before and after, and read in the answer which cookie was removed.

### Group 3 - Sessions (data lives on the server, the cookie carries only an ID)

API 7 - GET /sessions/create?data=my secret data. Send it. The answer shows a session id - a random animal plus a number, like cat42 - and Postman's jar gains a cookie named session_id with exactly that value. Now verify on the server: in the EC2 terminal, inside services/panda, run cat cookie_sessions.txt - your line is there: the id, your data, and the expiry time. The data never travelled back to you in a cookie; only the id did.

```
cat cookie_sessions.txt
```

API 8 - GET /sessions/data. Just Send - Postman attaches your session_id cookie by itself, and your data from API 7 comes back. Two proofs that the cookie is the key: (1) in the Cookies window, delete the session_id cookie and Send again - the data is gone, an error comes instead; (2) send the cookie by hand - Headers, Key = Cookie, Value = session_id=cat42 (use your real id) - and the data returns. Expiry test: a session lives 600 seconds (10 minutes). After that, this API answers 410 Gone, and your line has been removed from cookie_sessions.txt - check the file again.

### Group 4 - Tokens (you carry the key yourself)

API 9 - GET /tokens/generate. Every Send returns a fresh UUID, a long random token like 550e8400-e29b-41d4-a716-446655440000. Important: this token is stored nowhere - check both session files on the server, it is in neither. It is only a random number; by itself it opens nothing. The next API is the useful version.

API 10 - GET /token-sessions/create?data=token data. Send it and copy the token from the answer - you will paste it in the next three APIs. Server check: cat token_sessions.txt inside services/panda shows your token with your data. Like sessions, a token session lives 600 seconds.

```
cat token_sessions.txt
```

API 11 - GET /token-sessions/data-by-url?token=<paste your token>. Your data comes back. The token travels inside the URL itself - easy, but visible: it lands in browser histories and server logs. Now change one single character of the token and Send again: no data, an error. The token is the key; a near-copy is not the key.

API 12 - GET /token-sessions/data-by-header. Same data, cleaner transport. Headers tab: Key = Authorization, Value = Bearer <your token> (the word Bearer, a space, then the token). Send - the same data returns, and nothing secret sits in the URL. A wrong or missing token gives 401.

### Group 5 - Login and JWT (a signed token that carries its own proof)

API 13 - POST /auth/login. Set the method to POST. Body, raw, JSON:

```
{"username": "arjun", "password": "arjun123"}
```

Send. The answer contains a JWT - one long token in three parts joined by dots. Copy it; the next API needs it. Where did the password get checked? Against the file services/panda/userdatabase.txt on the server - open it and see the three demo users (arjun, priya, rohan, each with their password). Send once with a wrong password to see the 401. Optional but eye-opening: paste the JWT into jwt.io in your browser - you can read the username and the expiry time inside it. Anyone can read a JWT; what they cannot do is change it, because of the signature (the third part).

API 14 - GET /auth/profile. Headers: Authorization = Bearer <your JWT>. Send - your profile returns: first name, last name, address, city, hobbies. Look carefully: the password is never in the answer. Two more tests: Send with no header at all (401 - no token, no entry), and wait 180 seconds (3 minutes) and Send again with the same token - 401 again, because a JWT carries its expiry inside itself and this one has expired. Log in again (API 13) for a fresh token. Notice what the server did NOT do: it kept no list of your tokens - it verified the signature and the expiry from the token itself.

### Group 6 - Protected data (one treasure, three different doors)

APIs 15, 16 and 17 all guard the same treasure: the details in services/panda/data.txt on the server (a vault name, a launch code, a treasure location and more - read the file on the server to see it all). Each API accepts a different key, and the answer always includes a protected_by field naming the guard that let you in. Without the right key, each one answers 401 with a how_to_get_access hint - and never includes the data.

API 15 - GET /protected/by-cookie-session (key: the cookie session). First do API 7 in Postman, so your jar holds a session_id cookie. Then Send this API: the treasure opens, protected_by names the cookie session. Now delete the session_id cookie in the Cookies window and Send again: 401, no data. Same API, same Postman - the only difference is the cookie.

API 16 - GET /protected/by-uuid-token?token=<API 10 token>. Send with the UUID token from API 10: treasure opens, protected_by names the UUID token. Now the mix-up test: put your JWT (API 13) in the URL instead - the answer is the error unknown_token. This door does not even recognise the other key's shape.

API 17 - GET /protected/by-jwt (key: the JWT in a header). Headers: Authorization = Bearer <your JWT from API 13>. Send: treasure opens, protected_by names the JWT. Mix-up test in reverse: put the UUID token (API 10) as the Bearer value - the error is malformed_token, because a UUID is not shaped like a JWT at all.

The lesson of the whole group: the data never changed and the server never changed - only the key did. A real system chooses its guard the same way, per door.

## PART H - Troubleshooting

- Postman or the browser loads forever, then times out: port 5000 is not open in the security group (do Part E), or the instance's public IP changed after a stop/start (check Step A10 again). Remember that Postman's saved cookies belong to the old IP, too.

- Connection refused: the server is not running. On the server, check cat panda.log, and start it again (Part D, Steps D5 and D7/D9).

- 401 on API 14, 15, 16 or 17: the key is missing, wrong, or expired. JWTs live 180 seconds; sessions and token sessions live 600 seconds. Redo the create or login step and use the fresh key.

- Cookie APIs behave strangely in Postman: open the Cookies window. Is the cookie there? Is it saved under the IP you are actually calling? Did it expire?

- 'ensurepip is not available' when creating the venv: python3-venv is missing. Run sudo apt install -y python3-venv, then repeat Step D4.

- 'Address already in use' / port 5000 busy when starting: an old server is still running. Stop it with pkill -f wsgi.py, then start again.

- The web test page shows 'Failed to fetch': you opened the page as a file (file://...) instead of through the server. Use the Part F addresses - http://<PUBLIC-IP>:5000/web-test - so page and APIs share one origin.

## PART I - Finish properly (do not skip this)

I1. Stop the Panda server: in the EC2 terminal, run pkill -f wsgi.py (or press Ctrl+C in the terminal where it runs in the foreground).

I2. Stop the money: an EC2 instance bills you for every hour it runs, even if nobody uses it. In the EC2 console, select the instance, then Instance state: choose Stop instance if you will continue later (your disk and files survive; you will get a new public IP next start), or Terminate instance if the experiment is over (the machine is deleted forever).

You now know the full circle: create a cloud machine, enter it, prepare it, run a real web server on it, open exactly the doors it needs, and test its APIs like a professional - in the browser and in Postman. That is the daily work of a DevOps engineer.
