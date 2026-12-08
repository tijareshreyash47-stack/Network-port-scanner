
import socket

print("===== NETWORK PORT SCANNER =====")

target = input("Enter target IP address: ")

start_port = int(input("Enter starting port: "))
end_port = int(input("Enter ending port: "))

services = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    8080: "HTTP Proxy"
}

file = open("scan_results.txt", "w")

file.write("NETWORK PORT SCANNER RESULTS\n")
file.write("Target IP: " + target + "\n")
file.write("-----------------------------\n")

print("\nScanning started...")

for port in range(start_port, end_port + 1):

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)

    result = s.connect_ex((target, port))

    if result == 0:
        service = services.get(port, "Unknown Service")

        output = f"Port {port} OPEN - {service}"

        print(output)
        file.write(output + "\n")

    s.close()

file.write("-----------------------------\n")
file.write("Scanning completed!\n")

file.close()

print("\nScanning completed!")
print("Results saved in scan_results.txt")
