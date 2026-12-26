# Lesson 29 — Race Condition / TOCTOU [Software & Memory]

Lesson notes from the cybersecurity learning discussions (priority order), companion to the lab files in `../104-labs/`. Examples are for isolated lab environments only — your own VMs / lab apps, never real systems.

*Format note (user's call, 2026-12-26): the memory-category lessons are explained in a simple, kid-friendly format — short words, one story, no jargon without a plain explanation. Memory attacks are no longer skipped; they are explained this way.*

---

## The simple story

Imagine you have a piggy bank app. It says you have **$100**.

Now you press the **"Take out $100"** button on your phone — and at the **exact same moment**, you press it on your tablet too.

Watch what the app does, step by step, for each press:

1. **Check:** "Does he have $100?" → Yes.
2. **Give:** Here is your $100.

Both presses do the check **before** either one finishes giving. So:

- Phone: check → yes → gives $100.
- Tablet: check → yes → gives $100.

You only had $100. You walked away with **$200**.

Nobody lied. Nobody broke a password. The app told the truth both times — it just checked **too early**, and the world changed between the check and the give.

**That is a race condition.** Two actions race each other, and the attacker wins the race by doing the same action many times **at the same moment**, before the app updates its notes.

## The name: TOCTOU

TOCTOU is short for **Time Of Check To Time Of Use**.

In simple words:

- **Time of check** = the moment the app looks and says "this is fine."
- **Time of use** = the moment the app actually does the thing.

If something changes **between** the look and the do, the app acts on an old answer. The gap between check and use is the whole attack. Small gap, big damage.

A story version: a guard at a door checks your name on his list. You are on the list. Then, while you walk to the door, a friend swaps the list. The guard already said yes — so you walk in with the wrong list in place. The check was real. It just wasn't checked **at the moment it mattered**.

## Where you see it in real apps

- **Coupon / gift code "use one time only":** send the same code in 50 requests at the same moment. All 50 check "not used yet" before any one of them writes "used." One code, 50 prizes.
- **Money transfer / withdraw:** the piggy bank story above — balance checked twice, money given twice.
- **Limited seats / limited stock:** 100 people grab the "last ticket" in the same second; the shop sells one ticket 100 times.
- **Files on a computer (the system version):** a program checks "is this file safe to open?" and then opens it. In the tiny gap, the attacker swaps the file for a bad one. The program checked one file and opened a different one. This file version is the classic TOCTOU that the lab pack files under Software & Memory.

Notice: the attacker does not need to be clever with code. They need **timing** — many tries, fired at the same moment. Computers are fast, and "the same moment" is easy to arrange with a simple script sending requests together.

## Why it works — in one line

The app treats **"I checked"** and **"I did it"** as two separate steps, and trusts the check to still be true when the doing happens. In a busy system, that trust is wrong.

## How to stop it — simple version

1. **Do the check and the action as ONE step.** Not "look, then later take." Look-and-take together, with nothing in between. In databases this is done with a single atomic operation — "take $100 **only if** the balance is still $100" as one indivisible instruction. If the balance already changed, the instruction fails instead of paying twice.
2. **Use a lock — one at a time.** Like a bathroom lock: while one request is checking-and-changing the balance, every other request waits outside. No two presses can be inside at the same moment, so the race has no room to happen.
3. **Mark it used in the same step.** For a coupon: the step that accepts the code must be the same step that marks it used — and the system must refuse a second use even if it arrives in the same instant (a unique rule in the database: this code can appear in the "used" list only once, ever).
4. **For files: check the thing you actually opened.** Open the file first, then check *that opened file* — not the name, not the path, because names can be swapped in the gap. (This is why the file version is a system lesson: the fix is "hold the real thing, then judge it.")

Simple rule to remember: **if the check and the use are two steps, an attacker lives in the gap. Make them one step, or lock the door while you work.**

## Why this lesson sits in [Software & Memory]

Honestly: it is only half a memory lesson. The coupon and money versions are pure logic-and-timing — no memory is harmed. The file version (check a file, then open it, with a swap in between) is the classic system form, and that is why the pack files it here. Either way, the heart is the same: **a gap in time, used as a weapon.**

Next is **#30 — Integer Overflow / Underflow [Software & Memory]**, in the same simple format: numbers in a computer have a biggest size, like a car odometer — and when they roll past the end, they start again at zero, which an attacker can use.

---

## Memory Map — #29 Race Condition / TOCTOU (tiny, simple words)

```
#29 RACE CONDITION / TOCTOU — winning by acting in the gap
  TOCTOU = Time Of Check To Time Of Use.
  the app CHECKS, then later it USES. if the world changes
  between the two, the app acts on an old answer.

THE STORY: piggy bank says $100. press "take $100" on phone
  and tablet at the SAME moment. both check "has $100? yes"
  before either finishes. $100 in the bank, $200 walks out.

SHAPES
  coupon "use once" × 50 requests at once → 50 prizes
  withdraw/transfer twice in the same instant → paid twice
  last ticket sold to 100 people in the same second
  file version: program checks a file, attacker SWAPS it,
    program opens the bad one (the system/TOCTOU classic)

WHY IT WORKS: check and use are TWO steps, and the app trusts
  the check to still be true later. attacker needs no clever
  code — just many tries fired at the same moment.

FIX (simple)
  check + act as ONE step ("take $100 only if balance is
    still $100" — one indivisible instruction)
  a LOCK: one request inside at a time, others wait
  mark "used" in the same step; database rule: only once, ever
  files: open first, then check THE OPENED THING, not its name

ONE LINE: if check and use are two steps, the attacker lives
  in the gap. Make them one step, or lock the door.
NEIGHBOURS: #27 Replay (an old message used again) — race is
            not an old message, it is two live ones colliding
```
