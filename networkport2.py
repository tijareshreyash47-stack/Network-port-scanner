
import socket

print("===== NETWORK PORT SCANNER =====")

target = input("Enter target IP address: ")

start_port = int(input("Enter starting port: "))
end_port = int(input("Enter ending port: "))

print("\nScanning:", target)
print("----------------------------")

for port in range(start_port, end_port + 1):

    s = socket.socket(socket.AF_INET12, socket.SOCK_STREAM)
    s.settimeout(0.5)

    result = s.connect_ex((target, port))

    if result == 0:
        print("Port", port, "is OPEN")

    s.close()

print("----------------------------")
print("Scanning completed!")
