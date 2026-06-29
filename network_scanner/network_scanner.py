import scapy.all as scapy
import socket
import threading
# importing Queue class from queue module which provides a thread-safe FIFO implementation
from queue import Queue
# Imports ipaddress module, which allows for IPv4 and IPv6 address manipulation and inspection
import ipaddress

# to call this in terminal: sudo python3 network_scanner.py

# defines a function to scan a given IP address and add the result to a queue
def scan(ip, result_queue):
    # Creates an ARP request packet targeted at the given IP address
    arp_request = scapy.ARP(pdst=ip)
    # Creates an Ethernet frame with a broadcast destination MAC address
    broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")
    # Combines the ARP request with the Ethernet frame to form the complete packet
    packet = broadcast/arp_request
    # Sends the packet and receives responses, waiting for 1 second. srp sends and receives packets at layer 2.
    answer = scapy.srp(packet, timeout=1, verbose=False)[0] # use 0 to grab first response

    # store information about clients
    clients = []
    # iterates over the received answers
    for client in answer:
        # Extracts the IP and MAC addresses from the response
        client_info = {"IP": client[1].psrc, "MAC": client[1].hwsrc}
        # Attempts to resolve the hostname of the IP address
        try:
            # Retrieves the hostname for the given IP address
            hostname = socket.gethostbyaddr(client_info["IP"])[0]
            # Adds the hostname to the client information
            client_info["Hostname"] = hostname
        # Handles errors that occur during hostname resolution
        except socket.herror:
            # Sets the hostname to "Unknown" if resolution fails
            client_info["Hostname"] = "Unknown"
        # Appends the client information to the list
        clients.append(client_info)
    # Puts the list of clients into the result queue
    result_queue.put(clients)

# Defines a function to print the scanning results
def print_result(result):
    # Prints the header for the results table
    print("IP" + " "*20 + "MAC" + " "*20 + "Hostname")
    # Prints a separator line
    print("-"*80)
    # Iterates over list of clients
    for client in result:
        # Prints the IP, MAC address, and hostname of each client
        print(client["IP"] + "\t\t" + client["MAC"] + "\t\t" + client["Hostname"])

# Defines the main function to perform network scanning on a given CIDR network
def main(cidr):
    # Creates a queue to store the results from each thread
    results_queue = Queue()
    # initalises an empty list to store the threads
    threads = []
    # Creates an ip network object from the given CIDR, allowing iteration over all hosts in the network
    network = ipaddress.ip_network(cidr, strict=False)

    # Iterates over all host addresses in the network
    for ip in network.hosts():
        # Creates a new thread to scan the current IP address and store the result in the queue
        thread = threading.Thread(target=scan, args=(str(ip), results_queue))
        thread.start()
        # Adds the thread to the list of threads
        threads.append(thread)
    
    for thread in threads:
        # Waiting for each thread to complete
        thread.join()
    # Initalises an empty list to store all client information
    all_clients = []
    # loops while the result queue is not empty
    while not results_queue.empty():
        # Retrieves and extends the list of clients with results from the queue
        all_clients.extend(results_queue.get())

    # Calls the function to print the final list of clients
    print_result(all_clients)

if __name__ == "__main__":
    cidr = input("Enter network ip address: ")
    main(cidr)

