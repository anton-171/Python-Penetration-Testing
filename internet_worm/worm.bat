import os

def payload():
    # find home directory and infect in home directory of the target user
    home_dir = os.path.expanduser("~")
    infected_file = os.path.join(home_dir, "infected.txt")
    with open(infected_file, "w") as f:
        f.write("This system has been infected.")
        print("Payload executed: infected.txt created")


def main():
    payload()

if __name__ == "__main__":
    main()
