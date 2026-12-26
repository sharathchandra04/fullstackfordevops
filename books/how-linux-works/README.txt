HOW LINUX WORKS — CONDENSED
============================

What this pack is
-----------------
A condensed, editable version of How Linux Works: What Every
Superuser Should Know, for someone who already works with Linux
every day and wants to understand what is happening underneath the
commands, not to learn the commands themselves.

It is not a replacement for the book, and it is not a copy of it.
Each file is a set of original summary notes, in plain language,
that pull out the ideas, mechanisms, and practical judgements from
one chapter and leave out the long walkthroughs. If you need the
full detail, go back to that chapter in the book.

The book it is based on
-----------------------
How Linux Works: What Every Superuser Should Know, 3rd Edition
(Early Access 2021), by Brian Ward, No Starch Press.
ISBN 978-1-7185-0040-2.

The copy used as a reference is a 464-page PDF. The main text,
Chapters 1 to 17, runs from page 1 to page 418 — 418 pages in
total. The Bibliography starts on page 419 and the Index on page
423. This version covers those 418 pages in about 191 pages of
notes, a little under half the original length. The saving comes
almost entirely from cutting tutorial material, not from cutting
the operating-system explanations.

Who this is for, and what it assumes
------------------------------------
For a developer / DevOps reader who already uses Linux, and Ubuntu
in particular, from the terminal every day.

It assumes you are comfortable with the shell, files and
directories, sudo, systemd, users and groups, basic networking,
and containers. It also assumes the background of an AWS Solutions
Architect and a Kubernetes Certified Administrator (CKA): cloud
networking and storage, service deployment, and containers and
orchestration in practice. Nothing here explains those things
from scratch.

So command-line utility tutorials are cut short throughout. You
will not find step-by-step introductions to ls, cp, mv, grep, find,
tar, or the shell itself. What is kept, and kept in full where it
matters, is the Linux operating system itself: the kernel, the boot
process, devices, filesystems, processes, user space, logging, and
networking.

One exception is deliberate. File and directory permissions are
kept deep, even though they are attached to commands you already
know. Permissions are where the operating system's security model
meets everyday work — owners, groups, modes, setuid and setgid,
sticky bits, symbolic links, and sudo — and misunderstanding them
causes real failures in production and in containers.

The format
----------
One editable text file per chapter — 17 files in total — plus this
README. The files are plain text, not a PDF, so you can open any of
them in any editor, add your own notes, correct them, add examples
from your own systems, and keep them as a working reference.

01_The_Big_Picture.txt
02_Basic_Commands_and_Directory_Hierarchy.txt
03_Devices.txt
04_Disks_and_Filesystems.txt
05_How_the_Linux_Kernel_Boots.txt
06_How_User_Space_Starts.txt
07_System_Configuration.txt
08_Processes_and_Resource_Utilization.txt
09_Understanding_Your_Network_and_Its_Configuration.txt
10_Network_Applications_and_Services.txt
11_Introduction_to_Shell_Scripts.txt
12_Network_File_Transfer_and_Sharing.txt
13_User_Environments.txt
14_The_Linux_Desktop_and_Printing.txt
15_Development_Tools.txt
16_Compiling_Software_from_C_Source_Code.txt
17_Virtualization.txt

Each file is self-contained. Read the pack in order, or dip into a
single chapter when you need it, without reading the others first.
Cross-references to other chapters are named where they matter.

Chapter list and condensed targets
----------------------------------
Original pages are the book's printed pages. Condensed pages are
the approximate length of the notes for that chapter.

1. The Big Picture — p.1, 10pp → 4pp
2. Basic Commands and Directory Hierarchy — p.11, 36pp → 6pp
3. Devices — p.47, 22pp → 11pp
4. Disks and Filesystems — p.69, 48pp → 28pp
5. How the Linux Kernel Boots — p.117, 20pp → 15pp
6. How User Space Starts — p.137, 30pp → 18pp
7. System Configuration — p.167, 32pp → 16pp
8. Processes and Resource Utilization — p.199, 24pp → 17pp
9. Understanding Your Network and Its Configuration — p.223, 46pp → 25pp
10. Network Applications and Services — p.269, 22pp → 12pp
11. Introduction to Shell Scripts — p.291, 24pp → 4pp
12. Network File Transfer and Sharing — p.315, 20pp → 8pp
13. User Environments — p.335, 12pp → 4pp
14. The Linux Desktop and Printing — p.347, 16pp → 3pp
15. Development Tools — p.363, 22pp → 6pp
16. Compiling Software from C Source Code — p.385, 16pp → 5pp
17. Virtualization — p.401, 18pp → 9pp

Total: 418 original pages condensed to about 191 pages.

How each chapter file is structured
-----------------------------------
Every chapter file follows the same structure:

Title, book chapter, and original pages — which chapter the file
covers, where it starts, and its condensed target.

What you need to know — the essential ideas, in the order that
makes them easiest to follow, without tutorial detail.

How it works — the mechanism underneath: what the kernel, the
filesystem, the init system, or the network stack is doing, and
how the parts fit together.

What to use in practice — the commands, files, and settings you
will actually reach for, as a short checklist.

Common pitfalls — the easy mistakes with this topic, and what
they look like when they go wrong on a live system.

Developer / DevOps checklist — things to check, verify, or set
up for this topic in a server, cloud, or Kubernetes context.

Key terms — the vocabulary of the chapter, defined briefly.

How to use and edit this pack
-----------------------------
Read it in order the first time for the full picture, from Chapter
1 through devices, disks, boot, user space, processes, and
networking, to virtualization in Chapter 17. Or use it as a
reference: open the chapter for the topic you are working on,
read "How it works" first, then the practical checklist.

Because the files are plain text, edit them freely. Add a command
you use often, an example from a system you manage, or a warning
from an incident you have seen. That is the point of the format:
these notes are a starting point for your own working knowledge.
Keep a backup of the original files if you want to compare later.

A note on what this is not
--------------------------
These are original summary notes, written for this pack, not a
copy of the book. They do not reproduce its text, figures, or
examples at length. They summarise its ideas in different words,
and deliberately leave out material the book covers in full. If
you need the complete explanation, read the chapter in How Linux
Works itself. The book remains the authoritative source.
