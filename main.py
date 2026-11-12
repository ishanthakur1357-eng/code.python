import random

# Random number guessing game
secret_number = random.randint(1, 100)
tries = 0

print("Welcome to the Number Guessing Game!")
print("I picked a number between 1 and 100. Can you guess it?")

while True:
    guess = int(input("Enter your guess: "))
    tries += 1

    if guess < secret_number:
        print("Too low! Try again.")
    elif guess > secret_number:
        print("Too high! Try again.")
    else:
        print(f"Congratulations! You guessed the number in {tries} tries.")
        break
