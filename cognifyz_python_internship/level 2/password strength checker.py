import re

def check_password_strength(password):
    strength = 0

    # Check length
    if len(password) >= 8:
        strength += 1

    # Check uppercase letters
    if re.search(r"[A-Z]", password):
        strength += 1

    # Check lowercase letters
    if re.search(r"[a-z]", password):
        strength += 1

    # Check digits
    if re.search(r"\d", password):
        strength += 1

    # Check special characters
    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        strength += 1

    # Determine strength level
    if strength == 5:
        return "Strong Password 💪"
    elif strength >= 3:
        return "Moderate Password 🙂"
    else:
        return "Weak Password ⚠️"


# Main program
password = input("Enter a password to check its strength: ")
result = check_password_strength(password)
print(result)
