# Exercise 15 (Advanced) — Protected data behind a cookie session

**API:** `GET /protected/by-cookie-session`
**You will learn:** how the cookie-session guard behaves under
attack and under operations — fixation, revocation races, and
why "the server is the authority" is an operational property,
not just a design slogan.
**Do the [basic exercise](../exercises/15-protected-by-cookie-session.md) first.**

## The deeper picture

The basic exercise showed the happy path and the three 401
statuses. Production adds pressure the happy path never sees:

- **Session fixation.** If an attacker can plant a session ID
  in a victim's browser *before* login and the server keeps
  that ID after login, the attacker knows a valid ID for the
  victim's account. Panda's create endpoint mints a fresh
  random ID per call and never accepts a client-chosen ID —
  verify that below; it is the fixation defense, visible.
- **Revocation is instant — and total.** Deleting one line
  logs out exactly one session. There is no propagation delay,
  no cache to flush, because there is one file and one reader.
  Real systems pay for this property (a shared session store
  every service can reach) precisely because stateless tokens
  cannot offer it.
- **The file is the blast radius.** Anyone who can read
  `cookie_sessions.txt` holds every live session ID. In
  production that is why session stores sit behind network
  policy and never in a web root — the demo file's openness
  is for your eyes, not a pattern to copy.

## Break it and see

1. **Fixation attempt.** Set a cookie yourself —
   `curl -b "session_id=attacker1" .../protected/by-cookie-session`
   — then look for any Panda API that will *adopt* your
   chosen ID as a real session. **Expected:** none exists;
   `/sessions/create` always draws its own random ID. A
   chosen ID stays `unknown_session` forever.
2. **Revocation race.** Create a session, confirm the
   protected call works, delete the line from
   `cookie_sessions.txt`, and call again *without* touching
   the browser/jar. **Expected:** `401 unknown_session` on
   the very next request — the cookie in the jar is now a
   key to a lock that no longer exists.
3. **Two clients, one ID.** Copy a live session ID into a
   second jar (or a raw `-b "session_id=..."` call).
   **Expected:** both callers get in. Session IDs are bearer
   credentials — whoever presents the ID *is* the session.
   This is why real session cookies are `HttpOnly`, `Secure`,
   and why session theft equals account takeover.
4. **Expiry purge under load.** Set
   `SESSION_LIFETIME_SECONDS = 5` in `app/config.py`, restart,
   create a session, wait 6 seconds, then call
   `/sessions/data` *first* vs `/protected/by-cookie-session`
   *first* (two fresh sessions). **Expected:** both report
   expiry in their own dialect (`410` vs `401
   expired_session`) and both purge the line — the purge
   belongs to the lookup, not to one endpoint.
5. **Corrupt the store.** Append a garbage line (no commas)
   to `cookie_sessions.txt` and call both session APIs.
   **Expected:** nothing crashes; the line is ignored by the
   parser. Note the design choice: skip-bad-lines favors
   availability over strictness — argue the other side in
   the check-yourself.

## Check yourself

- Panda's session IDs come from 10,000 combinations. An
  attacker who can make unlimited requests can enumerate
  them. What three production controls close that hole
  (think: ID space, rate limits, monitoring)? Which one does
  switching to UUID session IDs (Exercise 16's world) give
  you for free?
- Your service runs as 3 replicas behind a load balancer,
  each with its own `cookie_sessions.txt`. Describe exactly
  how login intermittently "fails" for users, and the two
  standard fixes.
- Strictness vs availability in step 5: for a *banking*
  session store, which side do you pick, and what do you do
  when the parser meets a bad line at 3 AM?
