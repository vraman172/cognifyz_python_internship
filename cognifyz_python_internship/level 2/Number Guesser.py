import random

print("Welcome to Number Guesser!")

# Take range from the user
low = int(input("Enter the lower range: "))
high = int(input("Enter the upper range: "))

# Generate a random number within the range
secret_number = random.randint(low, high)

print(f"\nI have selected a number between {low} and {high}.")
print("Try to guess it!\n")

while True:
    try:
        guess = int(input("Enter your guess: "))

        if guess < secret_number:
            print("Too low! Try again.\n")
        elif guess > secret_number:
            print("Too high! Try again.\n")
        else:
            print(f"🎉 Congratulations! You guessed the number: {secret_number}")
            break

    except ValueError:
        print("⚠ Please enter a valid number.\n")
