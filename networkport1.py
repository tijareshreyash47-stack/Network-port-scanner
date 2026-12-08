
import socket

print("===== NETWORK PORT SCANNER =====")

target = input("Enter IP address (127.0.0.1 for your computer): ")

print("\nScanning target:", target)
print("------------------------------")

ports = [21, 22, 23, 25, 53, 80, 110, 443, 3306, 8080]

for port in ports:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)

    result = s.connect_ex((target, port))

    if result == 0:
        print("Port", port, "is OPEN")
    else:
        print("Port", port, "is CLOSED")

    s.close()

print("------------------------------")
print("Scanning completed!")
