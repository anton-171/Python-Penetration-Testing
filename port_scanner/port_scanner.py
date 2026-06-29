#Imports the socket library, which provides low-level networking interfaces.
import socket
import concurrent.futures
import sys

RED = "\033[91m"
GREEN = "\033[92m"
RESET = "\033[0m"

# Defines a function to format the results of the port scan.​
def format_port_results(results):
    # Initializes a string to hold the formatted results.​
    formatted_results = "Port Scan Results:\n"
    # Adds a header line with columns for Port, Service, and Status.​
    formatted_results += "{:<8} {:<15} {:<10}\n".format("Port", "Service", "Status")
    # Adds a separator line.​
    formatted_results += "-" * 85 + "\n"
    # Iterates over the scan results.
    for port, service, banner, status in results:
        # Checks if the port is open.
        if status:
            # Adds the port, service, and status to the results string, colored red for open ports.
            formatted_results += f"{RED}{port:<8} {service:<15} {'Open':<10}{RESET}\n"
            # Checks if a banner was retrieved.
            if banner:
                # Splits the banner into lines.
                banner_lines = banner.split("\n")
                for line in banner_lines:
                    # Adds each line of the banner to the results string, colored green.
                    formatted_results += f"{GREEN}{'':<8}{line}{RESET}\n"
    return formatted_results

# Defines a function to retrieve the banner from a socket.
def get_banner(sock):
    try:
        sock.settimeout(1)
        # Receives up to 1024 bytes from the socket, decodes the bytes to a string, and removes any leading or trailing whitespace.
        banner = sock.recv(1024).decode().strip()
        return banner
    except:
        return ""

# Defines a function to scan a single port on the target IP.
def scan_port(target_ip, port):
    try:
        # Creates a new TCP socket.
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Sets a 1-second timeout for the socket. Make sure not to wait for a reponse in an infinite loop.
        sock.settimeout(1)
        # Attempts to connect to the target IP and port. Returns 0 if the connection is successful
        result = sock.connect_ex((target_ip, port))
        # Checks if the connection was successful.
        if result == 0:
            try:
                # Attempts to get the service name for the port.
                service = socket.getservbyport(port, "tcp")
            except:
                service = "Unknown"
            # Retrieves the banner from the socket.
            banner = get_banner(sock)
            # Returns the port, service name, banner, and a status indicating the port is open.
            # elseif the connection was not successful.
            return port, service, banner, True
        else:
            # Returns the port, empty strings for the service and banner, and a status indicating the port is closed.
            return port, "", "", False
    except:
        return port, "", "", False
    # Ensures the following block always executes.
    finally:
        # Closes the socket.
        sock.close()

# Defines a function to scan a range of ports on the target host.
def port_scan(target_host, start_port, end_port):
    # Resolves the target host to an IP address.
    target_ip = socket.gethostbyname(target_host)
    # Prints a message indicating the start of the scan.
    print(f"Starting scan on host: {target_ip}")
    # Initializes an empty list to store the scan results.
    results = []
    # Creates a thread pool executor with a maximum of 400 threads.
    with concurrent.futures.ThreadPoolExecutor(max_workers=400) as executor:
        # Submits tasks to scan each port in the specified range and stores the futures in a dictionary.
        futures = {executor.submit(scan_port, target_ip, port): port for port in range(start_port, end_port + 1)}
        # Calculates the total number of ports to scan.
        total_ports = end_port - start_port + 1
        # Iterates over the completed futures.
        for i, future in enumerate(concurrent.futures.as_completed(futures), start=1):
            # Retrieves the result from the future.
            port, service, banner, status = future.result()
            results.append((port, service, banner, status))
            # Updates the progress on the same line.
            sys.stdout.write(f"\rProgress: {i}/total_ports ports scanned")
            # Flushes the output buffer to ensure the progress message is displayed.
            sys.stdout.flush()

    # Writes a newline to move to the next line.
    sys.stdout.write("\n")
    # Prints the formatted scan results.
    print(format_port_results(results))

if __name__ == "__main__":
    target_host = input("Enter your target IP: ")
    start_port = int(input("Enter the start port: "))
    end_port = int(input("Enter end port: "))

    port_scan(target_host, start_port, end_port)

# Example of how to run:
# 192.168.0.64, 1, 1000
# To open a port, run this command line in terminal: python3 -m http.server 9999 (9999 can be any number)

