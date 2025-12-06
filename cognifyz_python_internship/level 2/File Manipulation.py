def count_words(filename):
    try:
        with open(filename, "r") as file:
            text = file.read().lower()  # Convert to lowercase for uniformity

        # Replace punctuation with space
        for ch in ",.!?;:\"()[]{}":
            text = text.replace(ch, " ")

        words = text.split()

        word_count = {}

        # Count each word
        for word in words:
            word_count[word] = word_count.get(word, 0) + 1

        # Display results in alphabetical order
        print("\nWord Count (Alphabetical Order):")
        for word in sorted(word_count):
            print(f"{word}: {word_count[word]}")

    except FileNotFoundError:
        print("Error: File not found. Please check the filename!")


# Main Program
filename = input("Enter the filename (with extension): ")
count_words(filename)
