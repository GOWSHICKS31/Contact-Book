"""Menu-driven contact book that keeps its contacts in a JSON file."""

import json
import os

FILE_NAME = "contacts.json"


def load_contacts():
    """Return saved contacts, or an empty list if the file is missing or broken."""
    try:
        with open(FILE_NAME, encoding="utf-8") as file:
            contacts = json.load(file)
        if not isinstance(contacts, list):
            raise ValueError("not a list")
        for contact in contacts:
            if not all(isinstance(contact[key], str) for key in ("name", "phone", "email")):
                raise ValueError("bad contact")
        return contacts
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError):
        # Keep a copy of the broken file so it is not overwritten
        print(f"{FILE_NAME} is broken. Starting with an empty contact book.")
        try:
            os.replace(FILE_NAME, FILE_NAME + ".bak")
        except OSError:
            pass
        return []


def save_contacts(contacts):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(contacts, file, indent=4, ensure_ascii=False)


def ask_name(prompt, current=""):
    while True:
        name = input(prompt).strip() or current
        if name:
            return name
        print("  Name cannot be empty.")


def ask_phone(prompt, current=""):
    while True:
        phone = input(prompt).strip() or current
        digits = phone.replace(" ", "").replace("-", "").removeprefix("+")
        if digits.isdigit() and 7 <= len(digits) <= 15:
            return phone
        print("  Enter a phone number with 7 to 15 digits.")


def ask_email(prompt, current=""):
    while True:
        email = input(prompt).strip() or current
        if not email or ("@" in email and "." in email.split("@")[-1]):
            return email
        print("  Enter a valid email, or leave it blank.")


def show(contacts):
    if not contacts:
        print("No contacts found.")
        return
    for number, contact in enumerate(contacts, start=1):
        print(f"{number}. {contact['name']} | {contact['phone']} | {contact['email'] or '-'}")


def search(contacts, text):
    """Return contacts whose name contains the text, ignoring case."""
    text = text.strip().casefold()
    return [c for c in contacts if text in c["name"].casefold()]


def choose(contacts):
    """Search by name and let the user pick one contact."""
    matches = search(contacts, input("Name (or part of it): "))
    show(matches)
    if not matches:
        return None
    choice = input("Number of the contact (Enter to cancel): ").strip()
    if choice.isdecimal() and 1 <= int(choice) <= len(matches):
        return matches[int(choice) - 1]
    print("Cancelled.")
    return None


def add_contact(contacts):
    contacts.append({
        "name": ask_name("Name: "),
        "phone": ask_phone("Phone: "),
        "email": ask_email("Email (optional): "),
    })
    save_contacts(contacts)
    print("Contact added.")


def edit_contact(contacts):
    contact = choose(contacts)
    if contact is None:
        return
    print("Press Enter to keep the current value.")
    contact["name"] = ask_name(f"Name [{contact['name']}]: ", contact["name"])
    contact["phone"] = ask_phone(f"Phone [{contact['phone']}]: ", contact["phone"])
    contact["email"] = ask_email(f"Email [{contact['email']}]: ", contact["email"])
    save_contacts(contacts)
    print("Contact updated.")


def delete_contact(contacts):
    contact = choose(contacts)
    if contact is None:
        return
    if input(f"Delete {contact['name']}? (y/n): ").strip().lower() == "y":
        contacts.remove(contact)
        save_contacts(contacts)
        print("Contact deleted.")
    else:
        print("Cancelled.")


def main():
    contacts = load_contacts()
    while True:
        print("\n1. Add\n2. List\n3. Search\n4. Edit\n5. Delete\n6. Exit")
        choice = input("Choose (1-6): ").strip()
        if choice == "1":
            add_contact(contacts)
        elif choice == "2":
            show(contacts)
        elif choice == "3":
            show(search(contacts, input("Name (or part of it): ")))
        elif choice == "4":
            edit_contact(contacts)
        elif choice == "5":
            delete_contact(contacts)
        elif choice == "6":
            break
        else:
            print("Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
