# Audit and Security Hardening of a Minimal Android Client–Server Application
 
A hands-on security audit built from scratch for an academic mini-project
(Bachelor Sécurité Informatique et Réseaux, EST Guelmim). The system — a
Kotlin Android app, a Flask REST API, a MariaDB database and an Nginx reverse
proxy — was deliberately built with three well-known vulnerability classes,
each demonstrated with reproducible evidence, then fixed, then re-tested with
the exact same attack to confirm the fix.
 
If you are a student encountering these three vulnerability classes for the
first time, this repository is meant to be read as a worked example, not just
graded homework.
 
## The three findings
 
| ID | Weakness | Reference | Fix |
|----|----------|-----------|-----|
| T1 | Insecure (cleartext) communication | OWASP Mobile M5 / CWE-319 | Enforced TLS, lab CA, firewall |
| T2 | Broken object-level authorization (IDOR) | OWASP API1:2023 / CWE-639 | Ownership check on every request |
| T3 | SQL injection | CWE-89 | Parameterized queries, hashed passwords |
 
Each one is documented in the full report with: weakness, preconditions,
reproduction steps, evidence, impact, severity, fix, and retest result.
 
## Repository layout
 
```
app.py          vulnerable version (v1) — do not deploy this anywhere real
app_v2.py       fixed version (v2): parameterized queries, bcrypt password
                hashing, and ownership check on GET /users/{id}
configs/        Nginx configuration used in v2 (HTTP -> HTTPS redirect, TLS)
lab-api.conf    Nginx location block routing /login and /users/ to Flask
```
 
## Git history
 
The vulnerable and fixed states are preserved as tags so the exact diff
between them can be inspected directly:
 
```
git log --oneline
git diff v1-vulnerable v2-fixed -- app.py app_v2.py
```
 
| Tag | State |
|-----|-------|
| `v1-vulnerable` | Original vulnerable API (T1, T2, T3 all present) |
| `v2-partial` | T2 and T3 fixed in code; T1 still open |
| `v2-fixed` | All three findings remediated and retested |
 
## Reproducing it
 
This code is intentionally insecure in its `v1-vulnerable` state and must
only be run on an isolated lab network, never exposed to the Internet or a
shared network, with fictitious data only.
 
```bash
# Dependencies
sudo apt install -y python3-flask python3-pymysql python3-bcrypt mariadb-server
 
# Database: users + tokens tables, two fictitious accounts
# (see the full report, Chapter 5, for the exact schema and seed data)
 
# Run the vulnerable version
python3 app.py
 
# Run the fixed version
python3 app_v2.py
```
 
Both listen on `127.0.0.1:5000`; Nginx (see `configs/`) is the public entry
point and the only part of the stack reachable from the network.
 
 
## Full report
 
The complete write-up — architecture, lab setup, baseline reconnaissance,
every attack with full evidence, every fix, every retest, and a "lessons
learned" chapter aimed at future readers — is in `report.pdf` / `report.tex`.
 
## Author
 
Abderrahmane Aroussi — École Supérieure de Technologie de Guelmim, Université
Ibn Zohr — Bachelor Sécurité Informatique et Réseaux, Semester 5, 2026–2027.
Supervised by Professor Asimi Younes.
 
## Disclaimer
 
This project is for educational purposes only. The vulnerable code in this
repository must never be deployed outside an isolated lab environment.
