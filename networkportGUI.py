
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import socket
import threading
import csv
from datetime import datetime

# ---------------- COLORS ----------------
BG = "#0B1120"
PANEL = "#151F32"
BUTTON = "#1E293B"
BUTTON_HOVER = "#334155"
TEXT = "#CBD5E1"
MUTED = "#94A3B8"
BLUE = "#38BDF8"
SELECTED = "#1E3A5F"
BORDER = "#263449"

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("Network Port Scanner")
root.geometry("1050x700")
root.minsize(850, 600)
root.configure(bg=BG)

# ---------------- VARIABLES ----------------
scan_results = []
history = []
stop_scan = False
scanning = False

services = {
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
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    8080: "HTTP Proxy"
}

# ---------------- STYLE ----------------
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Horizontal.TProgressbar",
    troughcolor=BUTTON,
    background=BLUE,
    bordercolor=BG,
    lightcolor=BLUE,
    darkcolor=BLUE
)

# ---------------- HEADER ----------------
header = tk.Frame(root, bg=BG, height=65)
header.pack(fill="x", padx=20, pady=(15, 5))

tk.Label(
    header,
    text="NETWORK PORT SCANNER",
    bg=BG,
    fg=BLUE,
    font=("Arial", 20, "bold")
).pack(side="left")

status_label = tk.Label(
    header,
    text="● Ready",
    bg=BG,
    fg="#22C55E",
    font=("Arial", 10, "bold")
)
status_label.pack(side="right", padx=10)

# ---------------- NAVIGATION ----------------
navbar = tk.Frame(root, bg="#111827")
navbar.pack(fill="x", padx=20, pady=10)

content = tk.Frame(root, bg=BG)
content.pack(fill="both", expand=True, padx=20, pady=10)

pages = {}
nav_buttons = {}

def create_page(name):
    page = tk.Frame(content, bg=BG)
    pages[name] = page
    return page

def show_page(name):
    if scanning and name != "Port Scanner":
        messagebox.showinfo(
            "Scan Running",
            "Please wait until the current scan finishes."
        )
        return

    for page in pages.values():
        page.pack_forget()

    pages[name].pack(fill="both", expand=True)

    for page_name, button in nav_buttons.items():
        if page_name == name:
            button.configure(
                bg=SELECTED,
                fg=BLUE,
                activebackground=SELECTED,
                activeforeground=BLUE
            )
        else:
            button.configure(
                bg=BUTTON,
                fg=TEXT,
                activebackground=BUTTON_HOVER,
                activeforeground=TEXT
            )

def add_nav_button(name):
    button = tk.Button(
        navbar,
        text=name,
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_HOVER,
        activeforeground=TEXT,
        font=("Arial", 10, "bold"),
        relief="flat",
        bd=0,
        padx=17,
        pady=12,
        cursor="hand2",
        command=lambda: show_page(name)
    )
    button.pack(side="left", padx=4, pady=5)
    nav_buttons[name] = button

# ---------------- DASHBOARD ----------------
dashboard = create_page("Dashboard")

tk.Label(
    dashboard,
    text="Welcome to Network Port Scanner",
    bg=BG,
    fg=TEXT,
    font=("Arial", 23, "bold")
).pack(pady=35)

tk.Label(
    dashboard,
    text="Scan a host for open TCP ports and identify common services.",
    bg=BG,
    fg=MUTED,
    font=("Arial", 12)
).pack(pady=5)

dashboard_card = tk.Frame(
    dashboard,
    bg=PANEL,
    padx=35,
    pady=25
)
dashboard_card.pack(pady=30)

tk.Label(
    dashboard_card,
    text="PORT SCANNER",
    bg=PANEL,
    fg=BLUE,
    font=("Arial", 17, "bold")
).pack(pady=10)

tk.Label(
    dashboard_card,
    text="Check open ports on systems you own or have permission to test.",
    bg=PANEL,
    fg=TEXT,
    font=("Arial", 10)
).pack(pady=10)

def dashboard_open():
    show_page("Port Scanner")

tk.Button(
    dashboard_card,
    text="OPEN PORT SCANNER",
    bg=BUTTON,
    fg=BLUE,
    activebackground=BUTTON_HOVER,
    activeforeground=BLUE,
    font=("Arial", 11, "bold"),
    relief="flat",
    padx=25,
    pady=12,
    cursor="hand2",
    command=dashboard_open
).pack(pady=15)

# ---------------- PORT SCANNER ----------------
scanner = create_page("Port Scanner")

tk.Label(
    scanner,
    text="Port Scanner",
    bg=BG,
    fg=BLUE,
    font=("Arial", 20, "bold")
).pack(anchor="w", pady=10)

input_panel = tk.Frame(scanner, bg=PANEL, padx=20, pady=20)
input_panel.pack(fill="x", pady=10)

tk.Label(
    input_panel,
    text="Target Host / IP Address",
    bg=PANEL,
    fg=TEXT,
    font=("Arial", 10, "bold")
).grid(row=0, column=0, sticky="w", padx=8, pady=8)

host_entry = tk.Entry(
    input_panel,
    bg=BUTTON,
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11),
    width=30
)
host_entry.grid(row=0, column=1, padx=8, pady=8)

tk.Label(
    input_panel,
    text="Start Port",
    bg=PANEL,
    fg=TEXT
).grid(row=1, column=0, sticky="w", padx=8, pady=8)

start_entry = tk.Entry(
    input_panel,
    bg=BUTTON,
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11),
    width=15
)
start_entry.insert(0, "1")
start_entry.grid(row=1, column=1, sticky="w", padx=8, pady=8)

tk.Label(
    input_panel,
    text="End Port",
    bg=PANEL,
    fg=TEXT
).grid(row=2, column=0, sticky="w", padx=8, pady=8)

end_entry = tk.Entry(
    input_panel,
    bg=BUTTON,
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11),
    width=15
)
end_entry.insert(0, "1024")
end_entry.grid(row=2, column=1, sticky="w", padx=8, pady=8)

# ---------------- RESULTS ----------------
result_panel = tk.Frame(scanner, bg=PANEL, padx=12, pady=12)
result_panel.pack(fill="both", expand=True, pady=10)

tk.Label(
    result_panel,
    text="Scan Results",
    bg=PANEL,
    fg=TEXT,
    font=("Arial", 13, "bold")
).pack(anchor="w", pady=5)

columns = ("Port", "Status", "Service")

tree = ttk.Treeview(
    result_panel,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=180, anchor="center")

tree.pack(fill="both", expand=True, pady=8)

style.configure(
    "Treeview",
    background=BUTTON,
    foreground=TEXT,
    fieldbackground=BUTTON,
    rowheight=27,
    bordercolor=BORDER
)

style.configure(
    "Treeview.Heading",
    background="#263449",
    foreground=TEXT,
    font=("Arial", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", SELECTED)],
    foreground=[("selected", BLUE)]
)

progress = ttk.Progressbar(
    scanner,
    orient="horizontal",
    mode="determinate"
)
progress.pack(fill="x", pady=8)

progress_label = tk.Label(
    scanner,
    text="Ready to scan",
    bg=BG,
    fg=MUTED
)
progress_label.pack(anchor="w")

# ---------------- SCANNING FUNCTION ----------------
def scan_ports(host, start_port, end_port):
    global stop_scan, scanning, scan_results

    stop_scan = False
    scanning = True
    scan_results = []

    total = end_port - start_port + 1

    root.after(0, lambda: tree.delete(*tree.get_children()))
    root.after(0, lambda: progress.configure(maximum=total, value=0))
    root.after(0, lambda: status_label.configure(
        text="● Scanning", fg=BLUE
    ))

    completed = 0

    try:
        for port in range(start_port, end_port + 1):
            if stop_scan:
                break

            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.4)

            result = sock.connect_ex((host, port))
            sock.close()

            if result == 0:
                service = services.get(port, "Unknown")
                record = (port, "Open", service)
                scan_results.append(record)

                root.after(
                    0,
                    lambda r=record: tree.insert("", "end", values=r)
                )

            completed += 1

            root.after(
                0,
                lambda v=completed: progress.configure(value=v)
            )

            root.after(
                0,
                lambda v=completed: progress_label.configure(
                    text=f"Scanned {v} of {total} ports"
                )
            )

    except Exception as error:
        root.after(
            0,
            lambda: messagebox.showerror("Scan Error", str(error))
        )

    finally:
        scanning = False

        history.append({
            "host": host,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "open_ports": len(scan_results)
        })

        root.after(0, finish_scan)

def finish_scan():
    status_label.configure(text="● Ready", fg="#22C55E")

    if stop_scan:
        progress_label.configure(text="Scan stopped")
    else:
        progress_label.configure(
            text=f"Scan completed. {len(scan_results)} open port(s) found."
        )

    update_history()

# ---------------- START SCAN ----------------
def start_scan():
    global scanning, stop_scan

    if scanning:
        return

    host = host_entry.get().strip()

    try:
        start_port = int(start_entry.get())
        end_port = int(end_entry.get())

        if not host:
            messagebox.showwarning("Input Error", "Enter a target host.")
            return

        if not (1 <= start_port <= end_port <= 65535):
            messagebox.showwarning(
                "Input Error",
                "Enter a valid port range between 1 and 65535."
            )
            return

        # Resolve the host before starting the scan
        socket.gethostbyname(host)

    except ValueError:
        messagebox.showerror("Input Error", "Ports must be numbers.")
        return

    except socket.gaierror:
        messagebox.showerror("Input Error", "Invalid hostname or IP address.")
        return

    stop_scan = False
    threading.Thread(
        target=scan_ports,
        args=(host, start_port, end_port),
        daemon=True
    ).start()

# ---------------- STOP SCAN ----------------
def stop_current_scan():
    global stop_scan

    if scanning:
        stop_scan = True
        progress_label.configure(text="Stopping scan...")

# ---------------- BUTTONS ----------------
button_frame = tk.Frame(scanner, bg=BG)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="START SCAN",
    bg=BUTTON,
    fg=BLUE,
    activebackground=BUTTON_HOVER,
    activeforeground=BLUE,
    relief="flat",
    font=("Arial", 10, "bold"),
    padx=25,
    pady=10,
    cursor="hand2",
    command=start_scan
).pack(side="left", padx=8)

tk.Button(
    button_frame,
    text="STOP SCAN",
    bg=BUTTON,
    fg="#F87171",
    activebackground=BUTTON_HOVER,
    activeforeground="#F87171",
    relief="flat",
    font=("Arial", 10, "bold"),
    padx=25,
    pady=10,
    cursor="hand2",
    command=stop_current_scan
).pack(side="left", padx=8)

# ---------------- HISTORY ----------------
history_page = create_page("History")

tk.Label(
    history_page,
    text="Scan History",
    bg=BG,
    fg=BLUE,
    font=("Arial", 20, "bold")
).pack(anchor="w", pady=15)

history_tree = ttk.Treeview(
    history_page,
    columns=("Host", "Date", "Open Ports"),
    show="headings",
    height=15
)

for col in ("Host", "Date", "Open Ports"):
    history_tree.heading(col, text=col)
    history_tree.column(col, width=230, anchor="center")

history_tree.pack(fill="both", expand=True, pady=10)

def update_history():
    history_tree.delete(*history_tree.get_children())

    for item in history:
        history_tree.insert(
            "",
            "end",
            values=(
                item["host"],
                item["date"],
                item["open_ports"]
            )
        )

# ---------------- EXPORT RESULTS ----------------
def export_results():
    if not scan_results:
        messagebox.showinfo("Export", "No scan results to export.")
        return

    filename = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")]
    )

    if filename:
        with open(filename, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Port", "Status", "Service"])
            writer.writerows(scan_results)

        messagebox.showinfo("Export", "Results exported successfully.")

# ---------------- STATISTICS ----------------
statistics = create_page("Statistics")

tk.Label(
    statistics,
    text="Statistics",
    bg=BG,
    fg=BLUE,
    font=("Arial", 20, "bold")
).pack(anchor="w", pady=15)

stats_card = tk.Frame(statistics, bg=PANEL, padx=35, pady=30)
stats_card.pack(pady=30)

tk.Label(
    stats_card,
    text="TOTAL OPEN PORTS IN LAST SCAN",
    bg=PANEL,
    fg=MUTED,
    font=("Arial", 11, "bold")
).pack(pady=10)

stats_value = tk.Label(
    stats_card,
    text="0",
    bg=PANEL,
    fg=BLUE,
    font=("Arial", 38, "bold")
)
stats_value.pack()

def update_statistics():
    stats_value.configure(text=str(len(scan_results)))

# ---------------- SETTINGS ----------------
settings = create_page("Settings")

tk.Label(
    settings,
    text="Settings",
    bg=BG,
    fg=BLUE,
    font=("Arial", 20, "bold")
).pack(anchor="w", pady=15)

tk.Label(
    settings,
    text="Application Theme: Dark Mode",
    bg=BG,
    fg=TEXT,
    font=("Arial", 13)
).pack(anchor="w", pady=15)

tk.Label(
    settings,
    text="Button Color: Dark Navy",
    bg=BG,
    fg=MUTED,
    font=("Arial", 11)
).pack(anchor="w", pady=5)

# ---------------- ABOUT ----------------
about = create_page("About")

tk.Label(
    about,
    text="About Network Port Scanner",
    bg=BG,
    fg=BLUE,
    font=("Arial", 20, "bold")
).pack(anchor="w", pady=20)

tk.Label(
    about,
    text=(
        "Network Port Scanner is a Python-based desktop application.\n\n"
        "It checks TCP ports and identifies common services.\n\n"
        "Developed using Python, Tkinter and Socket.\n\n"
        "Use this application only on systems you own or have permission to test."
    ),
    bg=BG,
    fg=TEXT,
    font=("Arial", 12),
    justify="left"
).pack(anchor="w", pady=15)

# ---------------- EXPORT BUTTON ----------------
tk.Button(
    history_page,
    text="EXPORT SCAN RESULTS",
    bg=BUTTON,
    fg=BLUE,
    activebackground=BUTTON_HOVER,
    activeforeground=BLUE,
    relief="flat",
    font=("Arial", 10, "bold"),
    padx=20,
    pady=10,
    cursor="hand2",
    command=export_results
).pack(pady=12)

# ---------------- NAVIGATION BUTTONS ----------------
for page_name in [
    "Dashboard",
    "Port Scanner",
    "History",
    "Statistics",
    "Settings",
    "About"
]:
    add_nav_button(page_name)

# ---------------- FINAL ----------------
def refresh_statistics():
    update_statistics()
    root.after(1000, refresh_statistics)

show_page("Dashboard")
refresh_statistics()

root.mainloop()
