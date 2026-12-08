# Exercise 16 (Advanced) — Protected data behind a UUID token

**API:** `GET /protected/by-uuid-token?token=<token>`
**You will learn:** the operational life of stored tokens —
leakage, revocation, and why "unguessable" is only one of the
three properties a token system needs.
**Do the [basic exercise](../exercises/16-protected-by-uuid-token.md) first.**

## The deeper picture

A stored UUID token system stands on three legs:

1. **Unguessable** — 2¹²² possibilities; brute force is not
   a practical attack. (Compare Exercise 15's 10,000 animal
   IDs, which are.)
2. **Stored** — the server keeps the list, so verification,
   expiry, and revocation are all possible. Exercise 9's
   unstored UUIDs fail this API precisely because they miss
   this leg.
3. **Kept secret in transit and at rest** — the leg this
   exercise attacks. Panda presents the token in the URL for
   visibility. URLs are the most-logged string in any system:
   server logs, proxy logs, browser history, analytics,
   `Referer` headers to third parties. Every one of those is
   a copy of your key.

Production token systems keep leg 3 by moving the token into
the `Authorization` header (Exercise 12), scoping tokens to
the least privilege they need, and rotating them. The demo
keeps the URL transport *so you can watch leg 3 wobble*.

## Break it and see

1. **The log leak.** Call the protected API with a valid
   token while watching Panda's terminal output.
   **Expected:** the request line — token included — is
   printed by the dev server, exactly as it would land in a
   production access log. Anyone with log access owns the
   token until expiry. Now do the same with Exercise 12's
   header transport and compare what the log shows.
2. **Revocation surgery.** With a valid token, delete *only*
   its line from `token_sessions.txt` and call again; then
   restart Panda and call again. **Expected:** `401
   unknown_token` both times — revocation survives restarts
   because the file is the system of record, not memory.
3. **Token transplant.** Take a token created on this Panda
   and present it to a *second* Panda instance (different
   folder/port) whose `token_sessions.txt` never saw it.
   **Expected:** `unknown_token`. Stored-token systems are
   only as portable as their store; there is no signature to
   carry trust across instances. Hold this thought for
   Exercise 17, where the same transplant *works*.
4. **Expiry is lazy.** Create a token, let it expire, and
   *don't call anything* — just watch `token_sessions.txt`.
   **Expected:** the dead line sits there until the next
   lookup purges it. Expiry here is enforced at read time,
   not by a cleaner process. What accumulates in a busy
   system that never reads old tokens?
5. **The generate trap, revisited.** Script 100 tokens from
   `/tokens/generate` and try them all. **Expected:** 100 ×
   `unknown_token`. Unguessability was never the gate —
   storage is. (And notice: Panda happily answers all 100.
   What would rate limiting change, and for which attacks
   does it actually matter here?)

## Check yourself

- Name the three legs above and map each Panda behavior —
  UUID format, `token_sessions.txt`, URL transport — to the
  leg it serves or weakens.
- Your team stores tokens in a file per server, then scales
  to 4 servers. Tokens start failing "randomly." Explain
  the failure in one sentence and give the standard fix.
- A token leaks via logs 2 minutes after creation, lifetime
  10 minutes. Walk the incident: what do you do in the
  first 5 minutes, and what property of stored tokens makes
  your response possible at all?
