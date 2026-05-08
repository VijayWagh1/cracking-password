# cracking-password
# Password Hashing & Lookup Demo

## Overview

This project is a Python-based password hashing demonstration tool that allows users to:

* Create secure password hashes using SHA-256
* Verify passwords against stored hashes
* Look up stored plain text passwords using matching hashes
* Run a local web interface for testing
* Understand password hashing and salting concepts

The project is designed for cybersecurity learning, password security demonstrations, and authorized lab environments only.

> ⚠️ Disclaimer: This project is strictly for educational and ethical cybersecurity purposes. Do not use it for unauthorized access or illegal activities.

---

# Features

* SHA-256 password hashing
* Random salt generation using Python secrets module
* Password verification system
* Hash lookup demonstration
* Local JSON database storage
* Interactive command-line menu
* Built-in local web interface
* Lightweight and beginner-friendly

---

# Technologies Used

* Python 3
* hashlib
* secrets
* JSON
* HTTP Server (optional demo)

---

# Project Structure

```bash
project/
│
├── cracking_password.py
├── password_hash_data.json
├── README.md
└── requirements.txt
```

---

# How Password Hashing Works

The project converts a plain text password into a secure SHA-256 hash.

Example:

```text
Password: admin123
Hash: 240be518fabd2724ddb6f04eeb9f9f...
```

The hash is generated using:

* SHA-256 hashing
* Random salt generation

This helps demonstrate how modern systems protect passwords.

---

# Technologies Used

* Python 3
* hashlib
* secrets
* json
* http.server
* urllib

---

# Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/password-hashing-demo.git
cd password-hashing-demo
```

## Run Program

```bash
python cracking_password.py
```

## Run Web Interface

```bash
python cracking_password.py web
```

Then open:

```text
http://localhost:8000
```

---

# Usage

## Run Program

```bash
python password_hash.py
```

---

# Example Workflow

## Menu Options

```text
1) Create and save password hash
2) Verify a plain text password against stored hash
3) Look up plain text password by hash
4) Show stored hash info
5) Run local web interface
6) Quit
```

---

## 2. Verify Password

```bash
Enter Password To Verify:
```

Output:

```text
Password Matched
```

---

## 3. Hash Lookup

The project can compare a provided hash against locally stored hash data and display the matching plain text password.

Example:

```text
✓ Hash found! Plain text password: admin123
```

---

# Security Concepts Demonstrated

## Salting

A salt is random data added before hashing:

```python
salt = secrets.token_hex(16)
```

Benefits:

* Prevents rainbow table attacks
* Makes identical passwords generate different hashes
* Improves overall password security

---

## Why Weak Passwords Fail

Common passwords like:

* 123456
* password
* admin123

can often be guessed quickly using dictionary attacks.

This project demonstrates why strong passwords matter.

---

# Educational Objectives

This project helps learners understand:

* Password hashing fundamentals
* SHA-256 hashing
* Salt generation
* Password verification logic
* Secure password storage concepts
* Local web application handling
* Cybersecurity basics using Python

---

# Best Practices

* Use long passwords
* Enable MFA
* Use password managers
* Never store plain text passwords
* Prefer bcrypt, Argon2, or scrypt in production

---

# Future Improvements

* Add bcrypt support
* Add Argon2 implementation
* GUI interface
* Password entropy checker
* Logging system
* Multi-threaded testing

---

# Legal Notice

This repository is created strictly for:

* Educational purposes
* Cybersecurity training
* Authorized penetration testing
* Research environments

The author is not responsible for misuse of this project.


