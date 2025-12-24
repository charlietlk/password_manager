# Password Manager CLI 

A small console password manager written in Python.  
Made as an educational project to practice: file I/O, functions, lists, validation, CLI UX, and basic security concepts.

---

## Features

- Master password access (SHA-256 hash)
- Add / View / Search / Edit / Delete entries
- Password masking in lists (shows only last 2 chars)
- Pretty table output (aligned columns)
- Colored messages (success / warning / error)
- Password generator
- Data stored locally in a text file

---

## Security Notes (Important)

This project is **for learning**.

- `Base64` is **NOT encryption** (it’s just encoding).
- `SHA-256` here is used only for checking the master password.
- Do **not** use this as a real password manager for sensitive accounts.

Planned improvement: real encryption (Fernet + key derivation).

---

## Tech Stack

- Python 3.10+ (works on Windows)
- `colorama` for colored console output

---

## How to Run

### 1) Install requirements
```bash
python -m pip install colorama

### 2) Run the app
python manager.py

---

## Project Files

manager.py — main program
master.txt — master password hash (local, ignored by git)
passwords.txt — saved entries (local, ignored by git)
master.txt and passwords.txt are ignored via .gitignore to avoid uploading sensitive data.

---

## Example (UI)

Clean header
Menu navigation
Table view for saved passwords

---

## Roadmap (v2 Ideas)

Real encryption (Fernet)
Hide password input (getpass)
Export / import (CSV/JSON)
Clipboard copy (optional)
Unit tests

---