# imports the pikepdf library, which is used to work with PDF files, including opening password-protected PDFs
import pikepdf
# Imports the itertools module, which provides functions for creating iterators for efficient looping
import itertools
import sys
# tqdm is a Python library to show progress bars for loops.
# Very handy for long-running tasks (e.g. downloading files, processing data)
from tqdm import tqdm
# Imports the string module, which contains a collection of string constants (e.g., ASCII letters, digits, punctuation).
import string
# It's from concurrent.futures module.Allows you to run tasks in multiple threads concurrently.
# Useful for I/O-bound tasks (like web requests, file I/O)
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
# Combining tqdm and ThreadPoolExecutor you get paralell execution (via threads) and a real time progress bar (via tqdm)
# tqdm tracks how many tasks are completed inside the thread pool.

# Defines a generator function that yields passwords of varying lengths.
def generate_passwords(chars, min_length, max_length):
    # Loops through each length from min_length to max_length.
    for length in range(min_length, max_length + 1):
        # Generates all possible combinations of the given characters for the current length.
        for password in itertools.product(chars, repeat=length):
            # Yields each generated password as a string.
            yield ''.join(password) 

# Defines a generator function that yields passwords from a wordlist file
def load_wordlist(wordlist_file):
    # Opens the wordlist file in read mode.
    with open(wordlist_file, "r") as file:
        # Iterates over each line in the file.
        for line in file:
            # Yields each line stripped of leading and trailing whitespace.
            yield line.strip()

# Defines a function that attempts to open a PDF file with a given password.
def try_password(pdf_file, password):
    try:
        # Attempts to open the PDF file with the given password
        with pikepdf.open(pdf_file, password=password) as pdf:
            # Password found
            print(f"[+] Password found: {password}")
            return password
    # Password is incorrect
    except pikepdf._core.PasswordError:
        # return none
        return None

# Defines the main function for decrypting the PDF
def decrypt_pdf(pdf_file, passwords, total_passwords, max_workers=4):
    # Creates a progress bar for the password attempts.
    with tqdm(total=total_passwords, desc="Decrypting PDF", unit="password") as pbar:
        # Creates a thread pool executor to handle concurrent tasks.
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submits tasks to try each password on the PDF file
            future_to_passwords = {executor.submit(try_password, pdf_file, pwd): pwd for pwd in passwords}

            # Iterates over the future results with a progress bar.
            for future in tqdm(future_to_passwords, total=total_passwords):
                # Retrieves the password associated with the current future.
                password = future_to_passwords[future]
                # Checks if the password was correct.
                if future.result():
                    # return the found password
                    return future.result()
                # if we have 100 passwords for example, and didn't find a password, it will update the pbar by 1 until 100
                pbar.update(1)
    print("Unable to decrypt PDF. Password is not found.")
    return None

if __name__ == "__main__":
    # the parser is used for help menu
    parser = argparse.ArgumentParser(description="Decrypt a password-protected PDF file.")
    # Using arguments with parser to take something from user
    parser.add_argument("pdf_file", help="Path to the password-protected PDF file.")
    # Our user can use either -w or wordlist
    parser.add_argument("-w", "--wordlist", help= "Path to the passwords list file.", default=None)
    parser.add_argument("-g", "--generate", action="store_true", help="Generate passwords on the fly.")
    # if user doesn't specify a minmum length, it will start generating from 1 character as default
    parser.add_argument("-min", "--min_length", type=int, help="Minimum length of password to generate.", default=1)
    parser.add_argument("-max", "--max_length", type=int, help="Maximum length of password to generate.", default=3)
    parser.add_argument("-c", "--charset", type=str, help="Characters to use for passwords generation", default=string.ascii_letters + string.digits + string.punctuation)
    parser.add_argument("--max_workers", type=int, help="Maximum workers of parallel threads", default=4)

    args = parser.parse_args()

    if args.generate:
        passwords = generate_passwords(args.charset, args.min_length, args.max_length)
        # To make our program show progress, need to have total passwords. 
        # Iterating through the generator one time, simply counting how many passwords it produces, sum(1 for _) means:  For each password generated, add 1.
        # At the end, you get the total number of possible passwords.
        total_passwords = sum(1 for _ in generate_passwords(args.charset, args.min_length, args.max_length))
    elif args.wordlist:
        passwords = load_wordlist(args.wordlist)
        total_passwords = sum(1 for _ in load_wordlist(args.wordlist))
    else:
        print("Either --wordlist must be provided or --generate must be specified.")
        exit(1)
    
    decrypted_password = decrypt_pdf(args.pdf_file, passwords, total_passwords, args.max_workers)

    if decrypted_password:
        print(f"PDF decrypted successfully with password: {decrypted_password}")
    else:
        print("Unable to decrypt PDF. Password not found.")


# to run program in terminal, follow this examples: 
# python3 cracker.py Encrypted.pdf -g -min 1 -max 4 -c 1234567890
# python3 cracker.py Encrypted.pdf -w wordlist.txt