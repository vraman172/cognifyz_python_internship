def fibonacci(n):
    sequence = []

    # First two Fibonacci numbers
    a, b = 0, 1

    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b

    return sequence


# Main program
terms = int(input("Enter the number of terms: "))

if terms <= 0:
    print("Please enter a positive integer.")
else:
    print("Fibonacci Sequence:")
    print(fibonacci(terms))
