# Cybersecurity Labs — Priority Order

Total: 104 labs, 9 categories.

Priority rule: 1) how often it shows up in real breaches, OWASP Top 10, and interviews, 2) relevance to full-stack, cloud, DevOps, and GenAI backend work, 3) prerequisites before advanced topics, 4) difficulty / how specialised it is.

## Priority 1 — Core Web & Identity (1–30)

1. SQL Injection
2. Cross-Site Scripting (XSS)
3. Broken Access Control / IDOR
4. Cross-Site Request Forgery (CSRF)
5. OS Command Injection
6. Path Traversal / Directory Traversal
7. File Inclusion (LFI/RFI)
8. Server-Side Request Forgery (SSRF)
9. Session Fixation / Session Hijacking
10. Session Token Theft
11. Brute Force / Password Spraying
12. Credential Stuffing
13. Password Cracking / Rainbow Tables
14. OAuth Token Abuse
15. MFA Fatigue / Push Bombing
16. NoSQL Injection
17. LDAP Injection
18. Server-Side Template Injection (SSTI)
19. XML External Entity (XXE)
20. Insecure Deserialization (Web)
21. Deserialization Attack
22. Clickjacking
23. Open Redirect
24. Web Cache Poisoning
25. Credential Replay
26. Privilege Escalation — Vertical / Horizontal
27. Replay Attack
28. Weak RNG
29. Race Condition / TOCTOU
30. Integer Overflow / Underflow

## Priority 2 — Network & Cryptography Essentials (31–56)

31. Port Scanning
32. Packet Sniffing / Spoofing
33. Man-in-the-Middle
34. ARP Cache Poisoning
35. DNS Spoofing
36. IP Spoofing
37. TCP Session Hijacking
38. TCP Reset Attack
39. DHCP Spoofing
40. Evil Twin
41. DNS Pharming / Kaminsky
42. BGP Hijacking
43. MitM TLS
44. Downgrade Attack
45. Heartbleed
46. POODLE / BEAST / CRIME
47. MD5 Collision Attack
48. Brute Force Keys
49. RSA Attacks
50. Hash Length Extension Attack
51. Padding Oracle Attack
52. Timing Side Channel
53. TCP SYN Flood
54. UDP Flood
55. ICMP Flood
56. DoS / DDoS

## Priority 3 — Cloud, DevOps & System Hardening (57–77)

57. Misconfigured S3 Bucket
58. SSRF to Cloud Metadata
59. API Abuse
60. Prompt Injection / AI Jailbreak
61. Container / Kubernetes Escape (Cloud)
62. Container Escape
63. Service Misconfiguration Abuse
64. Privilege Escalation via SUID Binaries
65. Scheduled Task / Cron Abuse
66. Unquoted Service Path
67. DLL Hijacking
68. Sandbox Escape / Chroot Escape
69. Kernel Exploits
70. Set-UID Environment Variable Attack
71. Shellshock
72. Dirty COW
73. Pass-the-Hash / Pass-the-Ticket
74. Kerberoasting / AS-REP Roasting
75. Supply Chain Compromise
76. IoT Firmware Attacks
77. Bluetooth / WiFi Attacks (KRACK, Deauth)

## Priority 4 — Advanced Memory Exploitation (78–87)

78. Buffer Overflow (Stack, Heap, Off-by-One)
79. Format String Attack
80. Return-to-libc
81. ROP / JOP Chaining
82. Use-After-Free
83. Double Free
84. Heap Spraying
85. Null Byte Injection
86. Meltdown
87. Spectre

## Priority 5 — Malware & Human (88–104)

88. Phishing
89. Spear Phishing / Whaling
90. Business Email Compromise
91. Vishing / Smishing
92. Pretexting
93. Typosquatting
94. Watering Hole Attack
95. Baiting / Tailgating
96. Ransomware
97. Virus / Worm / Trojan
98. Remote Access Trojan
99. Spyware / Keylogger
100. Web Shell
101. Persistence via Registry / Startup / Systemd
102. Fileless Malware / Living off the Land
103. Rootkit
104. Botnet Command and Control
