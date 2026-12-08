MAX_LINES = 3
MAX_BET = 100
MIN_BET = 1

def deposit():
    while True:
        amount = input("What would you like to deposit? $")
        if amount.isdigit():
            amount = int(amount)
            if amount > 0:
                break
            else:
                print("Amount must be greater than 0. Please try again.")
        else:
            print("Invalid input. Please enter a numeric value.")
    
    return amount

def get_number_of_lines():
    while True:
        lines = input(f"How many lines would you like to bet on? (1-{MAX_LINES}) ")
        if lines.isdigit():
            lines = int(lines)
            if 1 <= lines <= MAX_LINES:
                break
            else:
                print(f"Number of lines must be between 1 and {MAX_LINES}. Please try again.")
        else:
            print("Invalid input. Please enter a numeric value.")
    
    return lines

def main():
    balance = deposit()
    lines = get_number_of_lines()
    print(f"You have deposited ${balance} and are betting on {lines} lines.")

main()