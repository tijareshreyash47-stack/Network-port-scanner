
const net = require("net");
const os = require("os");

const target = process.argv[2] || "127.0.0.1";

const ports = [
    21, 22, 23, 25, 53,
    80, 110, 143, 443, 445,
    3306, 3389, 5432, 8080
];

function isPrivateOrLocalIPv4(ip) {
    const parts = ip.split(".").map(Number);

    if (parts.length !== 4 || parts.some(
        p => !Number.isInteger(p) || p < 0 || p > 255
    )) return false;

    return parts[0] === 10 ||
        parts[0] === 127 ||
        (parts[0] === 192 && parts[1] === 168) ||
        (parts[0] === 172 && parts[1] >= 16 && parts[1] <= 31);
}

if (net.isIP(target) !== 4 || !isPrivateOrLocalIPv4(target)) {
    console.log("Use a valid local or private IPv4 address.");
    process.exit(1);
}

function scanPort(port) {
    return new Promise((resolve) => {
        const socket = new net.Socket();
        let finished = false;

        function finish(isOpen) {
            if (finished) return;
            finished = true;
            socket.destroy();
            resolve({ port, status: isOpen ? "OPEN" : "CLOSED" });
        }

        socket.setTimeout(1000);

        socket.once("connect", () => finish(true));
        socket.once("timeout", () => finish(false));
        socket.once("error", () => finish(false));

        socket.connect(port, target);
    });
}

async function startScanner() {
    console.log("\n================================");
    console.log("       NETWORK PORT SCANNER");
    console.log("================================");
    console.log("Target:", target);
    console.log("--------------------------------");

    for (const port of ports) {
        const result = await scanPort(port);

        if (result.status === "OPEN") {
            console.log(
                `Port ${result.port} : ${result.status}`
            );
        }
    }

    console.log("--------------------------------");
    console.log("Scanning completed!");
}

startScanner();
