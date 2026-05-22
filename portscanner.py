# Import required libraries
import pyfiglet
import socket
import threading
import sys
from queue import Queue
from datetime import datetime

# Banner 
# Display ASCII art title using pyfiglet
print(pyfiglet.figlet_format("PORT SCANNER"))

#User Input 
# Take target host/IP from user
target = input("Enter Target: ")

# Hostname Resolution 
# Convert hostname into IP address
try:
    target_ip = socket.gethostbyname(target)
except socket.gaierror:
    print("[-] Hostname could not be resolved")
    sys.exit()

# Port Range 
# Fixed scanning range (can be modified if needed)
start_port = 1
end_port = 5000

# Display scan details
print("-" * 50)
print(f"Scanning: {target}")
print(f"IP: {target_ip}")
print(f"Ports: {start_port}-{end_port}")
print("-" * 50)

# Start time tracking
start_time = datetime.now()

# Thread Communication Queue 
# Queue stores all ports to be scanned
q = Queue()

# List to store open ports
open_ports = []

# Port Scanning Function 
def scan():
    """
    Worker function for threads.
    Each thread picks a port from the queue and scans it.
    """

    while not q.empty():

        port = q.get()

        try:
            # Create TCP socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            # Set timeout to avoid hanging
            s.settimeout(0.5)

            # Try connecting to target port
            result = s.connect_ex((target_ip, port))

            # If result is 0 → port is OPEN
            if result == 0:

                # Try to get service name (HTTP, SSH, etc.)
                try:
                    service = socket.getservbyport(port)
                except:
                    service = "unknown"

                print(f"[+] Port {port} OPEN ({service})")

                open_ports.append(port)

            # Close socket after checking
            s.close()

        except socket.timeout:
            # Happens when port does not respond in time
            print(f"[TIMEOUT] Port {port}")

        except socket.error:
            # Network/socket related errors
            print(f"[ERROR] Socket issue on port {port}")

        except Exception as e:
            # Any unexpected error
            print(f"[UNKNOWN ERROR] Port {port}: {e}")

        finally:
            # Mark task as completed for queue
            q.task_done()

# Fill Queue 
# Add all ports into queue for scanning
for port in range(start_port, end_port + 1):
    q.put(port)

# Multithreading Execution 
try:
    # Create worker threads
    for i in range(100):
        thread = threading.Thread(target=scan)
        thread.daemon = True
        thread.start()

    # Wait until all ports are scanned
    q.join()

except KeyboardInterrupt:
    # Handle Ctrl + C safely
    print("\n[!] Scan interrupted by user")
    sys.exit()

# Final Output 
end_time = datetime.now()

print("-" * 50)
print(f"Scan Completed")
print(f"Open Ports Found: {len(open_ports)}")
print(f"Time Taken: {end_time - start_time}")
print("-" * 50)