import requests # make requests to different sub domains to see if those subdomains actually exist, HTTP requests
# we are using a big list in subdomains.txt to check all subdomains
import threading

# target domain
domain = "youtube.com"

# Open subdomains.txt 
with open("subdomains.txt") as file:
    subdomains = file.read().splitlines() # read through all files with split lines

# discovered subdomains list
discovered_subdomains = []

# Creates a lock object to ensure thread-safe operations when accessing shared resources
lock = threading.Lock()

def check_subdomains(subdomain):
    # create a url with our subdomains and our domain
    url = f"http://{subdomain}.{domain}"
    try:
        # Make a HTTP GET request to the constructed URL
        requests.get(url)
    except requests.ConnectionError: # if we didnt't get connection
        pass
    else:
        # if we got connection to our url it will print below
        print("[+] Discovered subdomain: ", url)
        with lock:
            # appending to discovered subdomains list
            discovered_subdomains.append(url)


threads = []

# We are creating for each subdomain a new process, so each subdomain will have it's own process
for subdomain in subdomains:
    # ,)): Creates a new thread to execute the check_subdomain function with the current subdomain as an argument
    thread = threading.Thread(target=check_subdomains, args=(subdomain,))
    thread.start()
    threads.append(thread)

for thread in threads:
    # blocks the main program until the thread completes
    thread.join()

# save our results in our discovered_subdomains.txt
with open("discovered_subdomains.txt", "w") as f:
    # Iterates over each discovered subdomain in the list.
    for subdomain in discovered_subdomains:
        # Writes the subdomain to the file.
        print(subdomain, file=f)