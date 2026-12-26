# Lesson 30 — Integer Overflow / Underflow [Software & Memory]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

*Format note: memory-category lessons are explained in the simple, kid-friendly format (user's call, 2026-12-26) — short words, one story, jargon always translated.*

---

## The simple story

Think of the number counter on a bicycle, or the odometer in an old car — the rolling counter that shows how far you have gone.

It has a **last number**. Old counters stop at **9999**. What happens one step after 9999?

It does not stop. It does not show 10000 — there is no room for a fifth wheel. It rolls over and shows **0000**.

A computer's numbers are the same. Every number in a computer lives in a box of a **fixed size**. A small box (called an 8-bit number) can hold 0 to 255. Ask it to hold 256 and it cannot — it rolls over and holds **0**. Ask for 257 and it holds **1**.

That rolling-over has a name:

- **Overflow** = the number got **too big** for its box and wrapped around to the **small** end.
- **Underflow** = the number got **too small** — it went **below zero** — and wrapped around to the **very big** end. (For boxes that only hold "zero and up" numbers: 0 minus 1 becomes 255. The smallest step down becomes the biggest number in the box.)

The computer does not complain. It does not stop. It quietly writes down the wrong, wrapped number and keeps working as if everything is fine. **The lie is silent.** That silence is what the attacker uses.

## A tiny example with real numbers

A game gives you a health box that holds 0 to 255.

- Your health is 250. You drink a magic drink: +10 health.
- 250 + 10 = 260 — too big for the box.
- The box wraps: 260 becomes **4**.
- The "super healing" drink nearly kills you.

Funny in a game. Now the same trick where money or safety lives.

## How the attacker uses it

**Trick 1 — the price that becomes tiny (or negative).**
A shop's program adds up your bill in a small box. The attacker adds many, many cheap items — or one item with a giant quantity — until the total **overflows** and wraps to a tiny number. The program checks "is the total less than his credit?" using the wrapped, tiny total. He pays almost nothing for a mountain of goods. (A famous cousin of this: a video game's score or a plane ticket total computed in too small a box.)

**Trick 2 — the size check that lies (this is the memory door).**
Programs often do this:

1. Read a number from the user: "my message is N units long."
2. Check: "Is N small enough? Is N less than the box I have ready (say, 100)?"
3. Make room for N, then copy the message in.

The attacker sends a special N — one chosen so that when the program does a small sum (like N + a few extra for a header), the sum **overflows** and wraps to a tiny number. The check sees the tiny number and says "safe!" The program makes a tiny bit of room — but then copies the **real, huge** message into it. The extra spills over the edges of the box and overwrites things next to it in memory.

That spilling is exactly where the big memory attacks of Priority 4 (Buffer Overflow, #78) begin. **Integer overflow is often the key that unlocks the door for them**: the guard checked a number, the number lied, and the copy was too big for the room.

**Trick 3 — the count that goes backwards.**
A program counts how many tries you have left, or how many items are in a list, using a "zero and up" box. The attacker makes the count drop below zero — and instead of −1, the box shows the **biggest number there is**. Suddenly: unlimited tries (password guessing forever, #11's dream), or the program believes a nearly empty list is gigantic and reads far past its end.

## A true story — the video that broke YouTube's counter (harmless and famous)

In 2014 the music video "Gangnam Style" was watched so many times that it reached the biggest number YouTube's view counter could hold in its box (a 32-bit box, biggest value about **2.1 billion**). One more view and the counter would have wrapped into nonsense. YouTube had to rush and give the counter a **bigger box** (64-bit). They joked about it publicly — but it is the perfect picture of this lesson: nobody attacked it; the number simply outgrew its box, and a wrapped counter would have started showing wrong, tiny, or negative views.

And one serious one, in one line: in 2001, a version of a famous web server could be crashed and taken over through exactly Trick 2 — a wrapped size number letting a copy spill (this family of bug has a long CVE history in C programs; the shape is always "small box, trusted number").

## Why it works — in one line

The program **trusts its own arithmetic**, but the arithmetic silently wraps. Every check written as "is the number okay?" is useless if the number was already replaced by its wrapped twin before the check.

## How to stop it — simple version

1. **Use a big enough box.** If a value can grow (money, counts, sizes), give it a big box (64-bit) so real life cannot reach the end. (YouTube's fix.)
2. **Check BEFORE you add, not after.** Before doing `a + b`, ask "could this pass the top of the box?" — check the ingredients, not the finished sum, because the finished sum may already be the wrapped lie.
3. **Use tools that refuse to wrap.** Many languages and libraries offer "safe math" — adding that would overflow **stops with an error** instead of quietly wrapping. In newer languages (Rust is the famous one), the default behaviour in testing builds is exactly this: overflow = loud crash, never a silent lie. A crash is bad; a silent wrong number that passes a safety check is worse.
4. **Never let the user's number decide the room size alone.** Cross-check it: the size asked for, the size after any additions, and the size of the room must all agree — computed in a big box, checked at every step.
5. **Treat negative results as alarms.** If a count, a price, or a size can "go negative" in a box that allows signs, something already wrapped. Stop, don't continue.

Simple rule to remember: **a number in a computer is a counter with a last digit. Past the end, it doesn't stop — it starts again, and every check after that is checking a lie.**

## Where this lesson sits

#30 closes Priority 1 (lessons #1–#30). It is also a bridge: behind it stands the whole memory family of Priority 4 (#78 onwards) — overflow of *numbers* here, overflow of *boxes of text and data* there. When we reach them (in this same simple format), remember Trick 2: very often, the giant spill begins with a small number that wrapped.

Next is **#31 — TCP SYN Flood [Network]**, opening Priority 2 (Network & Cryptography): a server tricked into reserving a seat for thousands of guests who never arrive, until no real guest can sit down.

---

## Memory Map — #30 Integer Overflow / Underflow (tiny, simple words)

```
#30 INTEGER OVERFLOW / UNDERFLOW — the counter rolls over
  every number lives in a box of FIXED size. small box
  (8-bit) holds 0..255. ask for 256 → it holds 0.
  ask for 257 → it holds 1. below 0 → it holds 255.

  OVERFLOW  = too big → wraps to the SMALL end
  UNDERFLOW = below zero → wraps to the BIG end
  the computer says NOTHING. the wrong number looks normal.
  that silence is the weapon.

THE STORY: old car counter stops at 9999. one more step
  does not show 10000 — no room — it shows 0000.
  game health 250 + drink 10 = 260 → box holds 4.
  the "healing" drink nearly kills you.

ATTACKER'S TRICKS
  price wraps: giant bill rolls over to a tiny total →
    check passes, pays almost nothing
  size check lies (THE MEMORY DOOR): N + a little extra
    wraps small → "safe!" → tiny room made → huge copy
    spills over the edges → this OPENS #78 Buffer Overflow
  count goes backwards: tries-left drops below 0 → box
    shows the biggest number → unlimited tries (#11)

TRUE STORY: Gangnam Style hit the top of YouTube's 32-bit
  view counter (~2.1 billion) in 2014 → they rushed it a
  bigger 64-bit box before it could wrap.

FIX (simple)
  use a BIG box for money, counts, sizes (64-bit)
  check BEFORE adding, not after — the sum may already
    be the wrapped lie
  safe math: overflow = loud error, never silent wrap
    (Rust's way: a crash beats a lie)
  never let the user's number alone decide the room size
  a negative count/price/size = alarm bell. stop.

ONE LINE: past the end, the counter doesn't stop — it
  starts again, and every check after that checks a lie.
NEIGHBOURS: #29 Race Condition (a GAP IN TIME) — this one
            is a LIE IN A NUMBER. Both pass checks honestly
            written, on facts that quietly stopped being true.
```
