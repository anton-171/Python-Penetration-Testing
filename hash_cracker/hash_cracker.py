# : Imports the hashlib module, which provides tools for secure hash and message digest algorithms (e.g., MD5, SHA-1, SHA-256).
import hashlib
# Imports the itertools module, which provides functions for creating iterators for efficient looping.
import itertools
import string
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm
import argparse

# A list of supported hash algorithm names that the script can use for cracking.
hash_name = [
    "md5",
    "sha1",
    "sha224",
    "sha256",
    "sha384",
    "sha3_224",
    "sha3_256",
    "sha3_384",
    "sha3_512",
    "sha512"
]

# Defines a generator function that yields passwords of varying lengths
def generate_passwords(min_length, max_length, characters):
    # Loops through each length from min_length to max_length.
    for length in range(min_length, max_length + 1):
        #  Generates all possible combinations of the given characters for the current length.
        for pwd in itertools.product(characters, repeat=length):
            # Yields each generated password as a string.
            yield "".join(pwd)

# Defines a function that checks if the given password matches the target hash.
def check_hash(hash_fn, password, target_hash):
    # Hashes the password using the specified hash function, compares it to the target hash, and returns True if they match.
    return hash_fn(password.encode()).hexdigest() == target_hash

# Defines the main function for cracking the hash.
def crack_hash(hash, wordlist=None, hash_type = "md5", min_length=0, max_length=0, characters=string.ascii_letters + string.digits, max_workers=4):
    # Retrieves the hash function from the hashlib module based on the specified hash_type e.g. sha512.
    hash_fn = getattr(hashlib, hash_type, None)
    # Checks if the hash function is valid and supported.
    if hash_fn is None or hash_type not in hash_name:
        raise ValueError(f"[:] Invalid hash type: {hash_type} supported are {hash_name}")
    # Checks if a wordlist is provided.
    if wordlist:
        # Opens the wordlist file.
        with open(wordlist, "r") as f:
            # Reads all lines (passwords) from the wordlist.
            lines = f.readlines()
            # Gets the total number of passwords in the wordlist.
            total_lines = len(lines)
            # Prints the information about the cracking process.
            print(f"[+] Cracking hash {hash} using {hash_type} with a list of {total_lines} passwords")
            # Creates a thread pool executor to handle concurrent tasks.
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submits tasks to check each password from the wordlist
                futures = {executor.submit(check_hash, hash_fn, line.strip(), hash): line for line in lines}
                # Iterates over the future results with a progress bar.
                for future in tqdm(futures, total=total_lines, desc="Cracking hash"):
                    # Checks if the result matches the target hash.
                    if future.result():
                        # Returns the cracked password.
                        return futures[future].strip()
    # Checks if password generation parameters are provided.
    elif min_length > 0 and max_length > 0:
        # Calculates the total number of password combinations.
        total_combinations = sum(len(characters) ** length for length in range(min_length, max_length + 1))
        print(f"[+] Cracking hash {hash} using {hash_type} with generated passwords of lengths from {min_length} to {max_length}. Total combinations: {total_combinations}.")

        # Creates a thread pool executor to handle concurrent tasks.
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Initializes a list to store future tasks.
            futures = []
            # Creates a progress bar for the password generation and cracking process
            with tqdm(total=total_combinations, desc="Generating and cracking hash") as pbar:
                # Iterates over the generated passwords.
                for pwd in generate_passwords(min_length, max_length, characters):
                    # Submits a task to check the current password.
                    future = executor.submit(check_hash, hash_fn, pwd, hash)
                    futures.append(future)
                    pbar.update(1)
                    if future.result():
                        return pwd
    # if we didn't get a password from wordlist or password generating
    return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hash cracker")
    parser.add_argument("hash", help="The hash to crack.")
    parser.add_argument("-w","--wordlist", help="The path to the wordlist.")
    parser.add_argument("--hash_type", help="The has to use", default="md5")
    parser.add_argument("--min_length", type=int, help="The minmum length of password to generate.")
    parser.add_argument("--max_length", type=int, help="The maximum length of password to generate")
    parser.add_argument("-c", "--characters", help="The characters to use for password generation.")
    parser.add_argument("--max_workers", type=int, help="The maximum number of threads")

    args = parser.parse_args()

    cracked_password = crack_hash(args.hash, args.wordlist, args.hash_type, args.min_length, args.max_length, args.characters, args.max_workers)
    if cracked_password:
        print(f"[+] Found password: {cracked_password}")
    else:
        print("[!] Password not found.")

# Example on how to run this: go to google, type plain to sha512, type 785634, copy the hashcode, and write this command:
# python3 hash_cracker.py ef7b68866714615bffc1922f3ddab89ab9148e67d4ee0b7ba8a85df6c54144fc6e3bad4f72b20f4776973361d4a490ad8d806371ec3dc34d9718576020c81db0 --hash_type sha512 --min_length 5 --max_length 6 -c 1234567890
# can use wordlist by putting passwords in there
