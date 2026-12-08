
const net = require("net");
const os = require("os");
const readline = require("readline");

// Common port and service names
const services = {
    20: "FTP Data",
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    8080: "HTTP Proxy"
};

// Check local/private IPv4 address
function isAllowedIP(ip) {
    const p = ip.split(".").map(Number);

    if (
        net.isIP(ip) !== 4 ||
        p.some(n => n < 0 || n > 255)
    ) return false;

    return (
        p[0] === 10 ||
        p[0] === 127 ||
        (p[0] === 192 && p[1] === 168) ||
        (p[0] === 172 && p[1] >= 16 && p[1] <= 31)
    );
}

// Scan one TCP port
function scanPort(host, port) {
    return new Promise((resolve) => {
        const socket = new net.Socket();
        let finished = false;

        function finish(status) {
            if (finished) return;

            finished = true;
            socket.destroy();
            resolve({ port, status });
        }

        socket.setTimeout(1000);

        socket.on("connect", () => finish("OPEN"));
        socket.on("timeout", () => finish("CLOSED"));
        socket.on("error", () => finish("CLOSED"));

        socket.connect(port, host);
    });
}

// Scan ports in small batches
async function startScan(host, startPort, endPort) {
    let openCount = 0;
    let closedCount = 0;

    console.log("\n====================================");
    console.log("       NETWORK PORT SCANNER");
    console.log("====================================");
    console.log("Target IP :", host);
    console.log("Port Range:", startPort + " - " + endPort);
    console.log("------------------------------------");

    const batchSize = 50;
    const total = endPort - startPort + 1;

    for (
        let current = startPort;
        current <= endPort;
        current += batchSize
    ) {
        const batch = [];

        for (
            let port = current;
            port <= Math.min(current + batchSize - 1, endPort);
            port++
        ) {
            batch.push(scanPort(host, port));
        }

        const results = await Promise.all(batch);

        for (const result of results) {
            if (result.status === "OPEN") {
                openCount++;

                const service =
                    services[result.port] || "Unknown Service";

                console.log(
                    `[OPEN] Port ${result.port} | ${service}`
                );
            } else {
                closedCount++;
            }
        }

        const completed = Math.min(
            current + batchSize - startPort + 1,
            total
        );

        console.log(
            `Progress: ${completed}/${total} ports scanned`
        );
    }

    console.log("\n====================================");
    console.log("          SCAN SUMMARY");
    console.log("====================================");
    console.log("Total Ports  :", total);
    console.log("Open Ports   :", openCount);
    console.log("Closed Ports :", closedCount);
    console.log("Target       :", host);
    console.log("====================================");
    console.log("Scanning Completed!");
}

// User input
const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

console.log("\nNETWORK PORT SCANNER");
console.log("--------------------");

rl.question("Enter target private IPv4 address: ", (host) => {
    if (!isAllowedIP(host)) {
        console.log(
            "Invalid target. Use localhost or an authorized private IPv4 address."
        );
        rl.close();
        return;
    }

    rl.question("Enter starting port (1-65535): ", (start) => {
        rl.question("Enter ending port (1-65535): ", (end) => {
            const startPort = Number(start);
            const endPort = Number(end);

            if (
                !Number.isInteger(startPort) ||
                !Number.isInteger(endPort) ||
                startPort < 1 ||
                endPort > 65535 ||
                startPort > endPort ||
                endPort - startPort > 999
            ) {
                console.log("Invalid port range. Maximum 1000 ports.");
                rl.close();
                return;
            }

            rl.close();
            startScan(host, startPort, endPort);
        });
    });
});
