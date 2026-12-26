Designing Data-Intensive Applications — Condensed Version
=========================================================

What this pack is
-----------------
This is a condensed version of Designing Data-Intensive Applications by Martin Kleppmann, published by O'Reilly Media in 2017 (ISBN 978-1-491-90309-4, 491-page PDF). The book's main chapters, 1 to 11, total about 468 pages. This pack condenses them to about 184 pages — roughly 40% of the original — as one editable plain-text file per chapter, plus this README.

These are original summary notes, written in my own words from the user's uploaded copy of the book, which was used as a reference. They are not a copy of the book, and they do not reproduce its text at length. If you need the full detail, the examples, or the references at the end of each chapter, go back to the book itself. What this pack gives you is the durable part: the principles, the trade-offs, and the decision rules, in a form you can read quickly, search, and add your own notes to.

Who it is for
-------------
This condensed version is written for a developer / DevOps reader who makes system-design decisions — in this case, someone who is AWS Solutions Architect and Kubernetes CKA certified, and who works with distributed systems in production. It assumes you know SQL and relational databases, you have built web applications or network services, and you understand common network protocols such as TCP and HTTP. It does not assume you have built a database storage engine, and it does not try to make you able to.

The cuts follow from that audience. Tool tutorials are cut short: this is not a guide to installing or operating Kafka, Spark, Flink, Hadoop, or any one database. Those tools appear only as examples of the principles, so you can see where each one fits and what it trades off. Introductory and historical material is trimmed — the history of NoSQL, the Unix-tools walkthrough in Chapter 10, the MapReduce history — while the parts you have to get right in production are kept deep: storage engines, replication, partitioning, transactions, consistency and consensus, and exactly-once stream processing. Where the book gives you a choice between two designs, this pack keeps the reasoning behind the choice, because that is what you will actually use when you pick a technology or debug a system that is misbehaving.

How the book is organised
--------------------------
The book has three parts. Part I, Foundations of Data Systems, covers the ideas you need before you distribute anything: what reliability, scalability, and maintainability mean; data models and query languages; how databases store and retrieve data; and how data is encoded and how schemas evolve. Part II, Distributed Data, moves to data spread across many machines: replication, partitioning, transactions, the trouble with distributed systems, and consistency and consensus. Part III, Derived Data, covers batch processing and stream processing — how to build new datasets from existing ones, continuously or periodically.

The chapter list, with original and condensed page counts, is:

- Chapter 1: Reliable, Scalable and Maintainable Applications — original 24 pages, condensed to 8
- Chapter 2: Data Models and Query Languages — original 42 pages, condensed to 16
- Chapter 3: Storage and Retrieval — original 40 pages, condensed to 20
- Chapter 4: Encoding and Evolution — original 38 pages, condensed to 14
- Chapter 5: Replication — original 46 pages, condensed to 20
- Chapter 6: Partitioning — original 22 pages, condensed to 12
- Chapter 7: Transactions — original 52 pages, condensed to 24
- Chapter 8: The Trouble with Distributed Systems — original 46 pages, condensed to 18
- Chapter 9: Consistency and Consensus — original 66 pages, condensed to 26
- Chapter 10: Batch Processing — original 48 pages, condensed to 14
- Chapter 11: Stream Processing — original about 44 pages, condensed to 12

Total: about 468 pages condensed to about 184 pages.

What was cut, and what was kept
---------------------------------
Chapter 1 is cut hardest in proportion, because its job is to set up the vocabulary — reliability, scalability, maintainability — and a working reader needs the definitions and the load/performance framing, not the full exposition. Chapter 2 keeps the decision part — when to use a relational, document, or graph model — and cuts the historical survey and the deeper graph-language detail. Chapter 3 is kept relatively full, because storage engines are where the performance of everything else is decided. Chapter 4 is trimmed on the individual encoding formats you already use, and keeps the schema-evolution rules that break systems in production.

Part II is the core of the book and is kept fullest. Replication, partitioning, and transactions are the mechanisms you will configure, monitor, and debug; Chapter 8's faults, unreliable networks, and unreliable clocks are the reasons those mechanisms exist; and Chapter 9's linearizability, ordering, and consensus are the hardest ideas in the book and the ones most often misunderstood. Chapters 10 and 11 are cut more aggressively: the Unix-tools and MapReduce history in Chapter 10 is reduced to the design ideas it teaches, while joins, materialisation, and fault tolerance are kept; Chapter 11 keeps event streams, messaging versus partitioned logs, change data capture and event sourcing, time and windows, stream joins, and exactly-once processing.

How each chapter file is structured
-----------------------------------
Every chapter file follows the same structure, so you can read them in order or dip into one:

- Title, book chapter and original pages, condensed target, and an audience note.
- What you need to know: the essential ideas and vocabulary, with no assumed prior knowledge of that chapter's topic.
- How it works: the mechanisms, algorithms, and trade-offs, in enough depth to reason about them.
- What to use in practice: decision rules — which approach fits which situation, and what to choose first.
- Common pitfalls: the mistakes the book warns about, and the ones that show up in production.
- Developer-DevOps checklist: a short list of questions to ask when you are designing, reviewing, or debugging a system in this area.
- Key terms: the vocabulary of the chapter, for quick reference.

How to use this pack
---------------------
Read it in order the first time: the ideas build on each other, and later chapters assume earlier ones — replication assumes the storage engines of Chapter 3, transactions assume replication and partitioning, stream processing assumes batch processing. After that, use it as a reference: pick the chapter for the problem in front of you, work through its checklist, and follow the cross-references to other chapters when a decision depends on them. Edit the files freely and add your own notes.

Files in this pack
------------------
01_Reliable_Scalable_and_Maintainable_Applications.txt
02_Data_Models_and_Query_Languages.txt
03_Storage_and_Retrieval.txt
04_Encoding_and_Evolution.txt
05_Replication.txt
06_Partitioning.txt
07_Transactions.txt
08_The_Trouble_with_Distributed_Systems.txt
09_Consistency_and_Consensus.txt
10_Batch_Processing.txt
11_Stream_Processing.txt
README.txt (this file)
