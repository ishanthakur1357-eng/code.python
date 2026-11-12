import random

print("Welcome to the game of odd and if!")

print("but this game has some few rules")

print('you have to choice between "odd" or "If" and then enter a number')

if input("Do you want to play 'odd' or 'if'? ") == "odd":
    print("You chose 'odd'")
else:
    print("You chose 'if'")

    print("You have to enter a number between 1 and 6")

    number = 0
    computer_number = 0
    score = 0

    number = int(input("Enter a number between 1 and 6: "))

    computer_number = random.randint(1, 6)

    print("computer number is", computer_number)

    print("to win the game you have to earn score above 15")

    while score < 15:

        if computer_number == number:
            print("Game Over!")
            break

        else:
            score += number

            print("Your score is: ", score)

answer = input("Play again? ")
if answer == "no":
    break
else:
    print("You chose to play again!")