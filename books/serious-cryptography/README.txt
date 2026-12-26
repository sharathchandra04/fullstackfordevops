SERIOUS CRYPTOGRAPHY - CONDENSED NOTES
========================================

What this pack is
-----------------
This is a condensed, practical version of Serious Cryptography:
A Practical Introduction to Modern Encryption, by Jean-Philippe
Aumasson, No Starch Press, 1st edition, 2017, 312 pages.

It is not the book. It is a set of original summary notes, written
in plain words, one editable text file per chapter, so you can read
the working core quickly, add your own notes, examples, and links,
and use it as a reference while you build and operate systems.

The book is a survey of modern encryption: how ciphers, hashes,
key exchange, signatures, and protocols such as TLS actually work,
and how they go wrong in practice. This pack keeps that practical
focus and cuts the parts a working developer or operator is least
likely to need day to day.

Source
------
Book: Serious Cryptography: A Practical Introduction to Modern
Encryption
Author: Jean-Philippe Aumasson
Publisher: No Starch Press
Edition: 1st edition, 2017 (ISBN 978-1-59327-826-7)
Length: 312 pages in total, 270 pages of chapters 1-14, plus
front matter and an index from page 271.

The notes were written from the user's own copy of the 1st edition,
used as a reference, and from the book's published contents. They
summarise and explain the ideas in the author's words, they do not
reproduce the book. No long passages are copied. If you want the
full proofs, figures, and code examples, read the book itself.

Who this is for
---------------
Developers and DevOps people who already know the concepts of
symmetric and asymmetric cryptography. That is the key assumption.

You are expected to know what encryption is, what a key is, what
public-key and private-key cryptography mean, and roughly how RSA,
Diffie-Hellman, and elliptic curves fit together. You do not need
to be a cryptographer, and you do not need a maths degree.

You do not need to be a complete beginner. If you have never heard
of symmetric or asymmetric cryptography, start with the book
itself, or with Chapters 1-3 in full, before using this pack. If
you already build APIs, run TLS, manage certificates, store
passwords, or review crypto code, this pack is aimed at you.

How it was condensed
---------------------
The book's 14 chapters run from page 1 to page 270. The condensed
version aims for about 150-170 pages of equivalent material, roughly
half the original length, by cutting in three places and keeping
one thing full:

1. Cut the introductory history and theory. Classical ciphers,
   the one-time pad in detail, and the deep theory in Chapters 1-3
   and 9 are shortened to what you need to make decisions.

2. Trim the algorithm chapters. Stream ciphers, RSA, Diffie-Hellman,
   and elliptic curves keep their practical core - how they work,
   what to use, and what goes wrong - and lose extended derivations
   and less-used variants.

3. Keep the practical core full. Block ciphers, hash functions,
   keyed hashing, authenticated encryption, and TLS are kept almost
   complete, because those are the chapters you will actually use
   when choosing AES modes, HMAC, AES-GCM, or a TLS configuration.

4. Make quantum an optional appendix. Chapter 14 is cut to about
   5 pages. It is background and future planning, not something to
   implement today.

Page-cut chart
--------------
Chapter, original pages, condensed target. Original lengths are
next chapter start minus current start, from the book's contents.

  Chapter                              Original    Condensed
  1  Encryption                            20           5
  2  Randomness                            18           8
  3  Cryptographic Security                14           6
  4  Block Ciphers                         24          20
  5  Stream Ciphers                        28          10
  6  Hash Functions                        22          16
  7  Keyed Hashing                         18          14
  8  Authenticated Encryption              18          16
  9  Hard Problems                         18           6
  10 RSA                                  20          12
  11 Diffie-Hellman                        16          10
  12 Elliptic Curves                       18          10
  13 TLS                                  16          16
  14 Quantum and Post-Quantum              20           5
  ----------------------------------------------------------
  Total chapters 1-14                     270         ~154

That is about 150-170 pages equivalent in total, down from 270
pages of chapters, and 312 pages for the whole book. Word counts
vary by chapter, because a condensed page here is a dense summary
page, not a typeset book page. Chapter 13 is kept at its full
16-page target because TLS is the most directly useful chapter
for DevOps, and Chapter 14 is kept short on purpose.

Files in this pack
------------------
One plain text file per chapter, named by chapter number:

  01_Encryption.txt
  02_Randomness.txt
  03_Cryptographic_Security.txt
  04_Block_Ciphers.txt
  05_Stream_Ciphers.txt
  06_Hash_Functions.txt
  07_Keyed_Hashing.txt
  08_Authenticated_Encryption.txt
  09_Hard_Problems.txt
  10_RSA.txt
  11_Diffie_Hellman.txt
  12_Elliptic_Curves.txt
  13_TLS.txt
  14_Quantum_and_Post_Quantum.txt
  README.txt (this file)

Each chapter file starts with its title, the book chapter and
original pages, its condensed target, and an audience note, then
follows the same structure so you can find things quickly:

  What you need to know
  How it works (concise)
  What to use / do in practice
  Common pitfalls - How things can go wrong
  Developer / DevOps checklist
  Key terms

Chapter 14 is marked OPTIONAL APPENDIX at the top. Read it after
the other chapters, not first.

How to use and edit the files
-----------------------------
These are plain .txt files on purpose. Open them in any text
editor, in your IDE, or in a notes app. There is no formatting to
fight, no PDF to convert, and nothing locked.

Suggested ways to use them:

- Read a chapter before you use that primitive: read Chapter 8
  before you choose an AEAD mode, Chapter 13 before you change a
  TLS configuration, Chapter 7 before you add HMAC to an API.

- Add your own notes directly in the file: your stack's library
  names, your cloud provider's defaults, links to your runbooks,
  and examples from your own codebase. Keep your additions under
  a heading such as MY NOTES so you can tell them apart later.

- Use the checklists as review checklists. The TLS checklist in
  Chapter 13, for example, is meant to be used before a launch
  and after any TLS or certificate change.

- Do not treat a condensed note as a specification. When you need
  exact parameters, test vectors, or wire formats, go to the book,
  the relevant RFC, or the library documentation.

A note on accuracy and limits
-----------------------------
These notes summarise a 2017 book. Cryptography has moved on in
places since then: TLS 1.3 is now standard, NIST has standardised
post-quantum algorithms, and some algorithms and recommendations
have changed. Where that matters, the notes say so, especially in
Chapters 13 and 14, but they are not a substitute for current
documentation, your TLS library's guidance, or your security
team's standards.

If you find an error, or a recommendation that is out of date for
your stack, correct it in your copy and note the date. That is
exactly why the files are editable text.

These are original summary notes for personal study, not a copy
of the book. Please do not redistribute them as a replacement for
the book, and buy or borrow the book if you want the full text.

--- End of README ---
