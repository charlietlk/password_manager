import os
import base64
import hashlib
import secrets
import string
import shutil

from colorama import init, Fore, Style

init(autoreset=True)

APP_VERSION = "1.0"
MASTER_FILE = "master.txt"
DATA_FILE = "passwords.txt"


def success(msg:str):
    print(Fore.GREEN + msg +  Style.RESET_ALL)
    
    
def error(msg: str):
    print(Fore.RED + msg + Style.RESET_ALL)
    
    
def warn(msg: str):
    print(Fore.YELLOW + msg + Style.RESET_ALL)
    
    
def info(msg: str):
    print(Fore.CYAN + msg + Style.RESET_ALL)


def hash_password(password: str) -> str:
    password_byte = password.encode('utf-8')
    hashed = hashlib.sha256(password_byte).hexdigest()
    return hashed


def ask_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        error("Input cannot be empty. Please try again.")
        

def term_width(default: int = 80) -> int:
    try:
        width = shutil.get_terminal_size().columns
        return width
    except Exception:
        return default
    

def wait_for_user():
    print()
    input("Press Enter to continue...")
    
    
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

        
def setup_master_password():
    if os.path.exists(MASTER_FILE):
        return True
    
    info("=== Setup Master Password ===")
    pw1 = input("Create master password: ")
    pw2 = input("Confirm master password: ")
    if pw1 != pw2:
        warn("Passwords do not match. Try again.")
        return False
    
    hashed = hash_password(pw1)
    with open(MASTER_FILE,"w") as f:
        f.write(hashed)
    success("Master password set up successfully.")
    return True


def check_master_password():
    with open(MASTER_FILE, "r") as f:
        saved = f.read().strip()
    
    for _ in range(3):
        pw1 = input("Enter master  password: ")
        hashed = hash_password(pw1)
        if hashed == saved:
            success("Access granted.")
            return True
        
        error("Incorrect password. Try again.")
            
    error("Too many failed attempts. Exiting.")
    return False
        
    
def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            pass
        return[]
    
    entries = []
    
    with open(DATA_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            parts = line.split(" | ")        
            
            if len(parts) != 3:
                warn("Broken entry found, skipping.")
                continue

            try:
                parts[2] = decrypt_password(parts[2])
            except Exception:
                warn("Broken password encoding, skipping entry.")
                continue
            
            entries.append(parts)

    return entries


def print_password_table(rows, title):
    print()
    info(f"\n === {title} ===\n")
    
    col_widths = (0, 0, 0)
    for entry in rows:
        col_widths = (
            max(col_widths[0], len(entry[0])),
            max(col_widths[1], len(entry[1])),
            max(col_widths[2], len(entry[2])),
        )
    col_widths = (
        max(col_widths[0], len("Site")),
        max(col_widths[1], len("Username")),
        max(col_widths[2], len("Password")),
    )
    
    separator = (
        "+" +
        "-" * (3+2) + "+" +
        "-" * (col_widths[0] + 2) + "+" +
        "-" * (col_widths[1] + 2) + "+" +
        "-" * (col_widths[2] + 2) +
        "+"
    )
    
    info(separator)
    info(f" | {'#'.ljust(3)} | {'Site'.ljust(col_widths[0])} | {'Username'.ljust(col_widths[1])} | {'Password'.ljust(col_widths[2])} | ")
    info(separator)
    for i, entry in enumerate(rows, 1):
        site = entry[0]
        username = entry[1]
        password = entry[2]
        info(f" | {str(i).ljust(3)} | {site.ljust(col_widths[0])} | {username.ljust(col_widths[1])} | {password.ljust(col_widths[2])} | ")
    info(separator)
        

def save_data(entries):
    entries.sort(key=lambda e: e[0].lower())
    
    with open(DATA_FILE, "w") as f:
        for entry in entries:
            temp_entry = entry.copy()
            temp_entry[2] = encrypt_password(temp_entry[2])
            parts  = " | ".join(temp_entry)
            f.write(parts + "\n")


def add_password():
    data = load_data()
    
    site = ask_non_empty("Name of the site: ")
    username = ask_non_empty("Your username: ")
    password = ask_non_empty("Your password: ")
    
    for entry in  data:
        existing_site = entry[0]
        if existing_site.lower() == site.lower():
            warn(f"An entry for site '{site}' already exists.")
            choice = input("Add anyway? (y/n): ").strip().lower()
            if choice != "y":
                warn("Operation cancelled.")
                return
            break
    
    data.append([site, username, password])
    save_data(data)
    success("Password added.")
    
    
def encrypt_password(password: str) -> str:
    password_byte = password.encode('utf-8')
    password_base64 = base64.b64encode(password_byte)
    password_base64 = password_base64.decode('utf-8')
    return password_base64
    

def decrypt_password(encoded: str) -> str:
    password_byte = encoded.encode('utf-8')
    password_byte = base64.b64decode(password_byte)
    password = password_byte.decode('utf-8')
    return password
    

def mask_password(password: str) -> str:
    if  len(password)  <= 2:
        return "*" *  len(password)
    return "*" * (len(password)-2) + password[-2:]

    
def generate_password_string(length: int = 12) ->  str:
    symbols = (string.ascii_lowercase) + (string.ascii_uppercase) + (string.digits) + (string.punctuation)
    list_symbols = []
    for every in range(0, length):
        random_symbol = secrets.choice(symbols)
        list_symbols.append(random_symbol)
    password = "".join(list_symbols)
    return password


def generate_password():
    while True:
        lenght_str = ask_non_empty("Enter desired password length (minimum 6, maximum 64): ")
        if not lenght_str.isdigit():
            error("Please enter a valid number.")
            continue
        
        lenght  = int(lenght_str)
        
        if lenght < 6:
            error("Password length should be at least 6.")
            continue
        
        if lenght > 64:
            error("Password length should not exceed 64.")
            continue
        
        break
    
    password = generate_password_string(lenght)
    
    success("Generated password: ")
    info (password)
    info("You can copy it from above.")
    return password


def view_passwords():
    data = load_data()
    if not data:
        warn("\n==== No saved passwords ====")
        return
    
    data.sort(key=lambda entry: entry[0].lower())
        
    rows = []
    for entry in data:
        site = entry[0]
        username =  entry[1]
        password = entry[2]
        hidden = mask_password(password)
        rows.append([site, username, hidden])
        
    print_password_table(rows, "Saved Passwords")

        
    
def search_password():
    data = load_data()
    if not data:
        warn("No passwords saved yet.")
        return
    
    query = ask_non_empty("Search by site name: ").lower()
    
    results = []
    
    for entry in data:
        site = entry[0]
        site_low  = site.lower()
        if query in site_low:
            results.append(entry)  
    
    if not results:
        warn("No matching passwords found")
        return
    
    info("\n=== Search Results ===")
        
    rows = []
    for entry in results:
        site = entry[0]
        username =  entry[1]
        password = entry[2]
        hidden = mask_password(password)
        rows.append([site, username, hidden])
        
    print_password_table(rows, "Search Results")
        
        
def edit_password():
    data = load_data()
    if not data:
        warn("No passwords saved yet.")
        return
    
    view_passwords()
    num = input("Number to edit:")
    
    if not  num.isdigit():
        error("Invalid number.")
        return
    
    num = int(num)
    index = num-1
    if not (0 <= index < len(data)):
        error("Invalid number.")
        return
    
    info("1. Edit site")
    info("2. Edit username")
    info("3. Edit password")
    
    choice = input("select: ")
    
    if choice == "1":
        new_site = input("new site: ")
        data[index][0] = new_site
    elif choice == "2":
        new_username = input("new username: ")
        data[index][1] = new_username
    elif choice == "3":
        new_password = input("new password: ")
        data[index][2] = new_password
    else:
        error("Invalid menu choice.")
        return
    
    save_data(data)
    success("Entry updated.")
    
    
def delete_password():
    data = load_data()
    
    if not data:
        warn("No passwords saved yet.")
        return
    
    view_passwords()
    num = input("Number to delete: ")
    if not num.isdigit():
        error("Invalid number.")
        return
    
    num = int(num)
    index = num-1
    
    if 0 <= index < len(data):
        entry = data[index]
        site = entry[0]
        username = entry[1]
        
        confirm = input(f"Delete '{site}' ({username})?  (y/n): ").strip().lower()
        if confirm != "y":
            warn("Deletion cancelled.")
            return
        
        deleted = data.pop(index)
        save_data(data)
        success(f"{deleted[0]} deleted")
    else:
        error("Invalid number.")


def show_password():
    data = load_data()
    if not data:
        warn("No passwords saved yet.")
        return
    
    view_passwords()
    num = input("Number to show password: ")
    if not num.isdigit():
        error("Invalid number.")
        return
    
    num = int(num)
    index = num-1
    if 0 <= index < len(data):
        entry = data[index]
        site = entry[0]
        username = entry[1]
        
        confirm = input(f"Show password for '{site}' ({username})? (y/n): ").strip().lower()
        if confirm != "y":
            warn("Operation cancelled.")
            return
        
        info(f"Site: {entry[0]}, Username: {entry[1]}, Password: {entry[2]}")
    else:
        error("Invalid number.")

      
def main():
    if not setup_master_password():
        return
    
    if not check_master_password():
        return
    
    while True:
        w = term_width()
        clear_screen()
        
        info("\n" + "=" * w)
        info("Password Manager".center(w))
        info(f"v{APP_VERSION}".center(w))
        info("=" * w + "\n")
        
        print()
        
        info("1. Add Password")
        info("2. View Passwords")
        info("3. Edit Passwords")
        info("4. Search Password")
        info("5. Delete Password")
        info("6. Show Password")
        info("7. Generate Password")
        info("8. Exit")
        
        choice = input("\nSelect: ").strip()

        if choice == "1":
            add_password()
            wait_for_user()
        elif choice == "2":
            view_passwords()
            wait_for_user()
        elif choice == "3":
            edit_password()
            wait_for_user()
        elif choice == "4":
            search_password()
            wait_for_user()
        elif choice == "5":
            delete_password()
            wait_for_user()
        elif choice == "6":
            show_password()
            wait_for_user()
        elif choice == "7":
            generate_password()
            wait_for_user()
        elif choice == "8":
            success("Goodbye!")
            break
        else:
            error("Wrong choice!")
            
            
if __name__ == "__main__":
    main()