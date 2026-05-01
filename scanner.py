import socket
import requests
import dns.resolver
import threading
from datetime import datetime
import ssl


import whois

# ---------------------------
# CONFIGURATION
# ---------------------------

COMMON_PORTS = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    443: "HTTPS",
    3306: "MySQL",
    5432: "PostgreSQL",
    6379: "Redis",
    8080: "HTTP-Alt"
}

COMMON_SUBDOMAINS = [
    "www", "mail", "admin", "api", "dev", "staging",
    "test", "portal", "dashboard", "app", "vpn"
]

# firewall rules (Routes)
# 

# ---------------------------
# MODULE 1: BANNER
# ---------------------------

def print_banner():
    print("="*60)
    print("   CYBER ATTACK SURFACE DISCOVERY TOOL (SAMPLE)   ")
    print("="*60)
    print(f"Started at: {datetime.now()}")
    print()

# ---------------------------
# MODULE 2: SUBDOMAIN ENUMERATION
# ---------------------------

def find_subdomains(domain):
    print(f"\n[+] Discovering subdomains for: {domain}\n")
    discovered = []

    for sub in COMMON_SUBDOMAINS:
        subdomain = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(subdomain)
            print(f"[FOUND] {subdomain} -> {ip}")
            discovered.append((subdomain, ip))
        except:
            pass  # Ignore if not found

    if not discovered:
        print("[-] No common subdomains found.")

    return discovered

# ---------------------------
# MODULE 3: PORT SCANNING
# ---------------------------

def scan_port(ip, port, results):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)

    try:
        result = sock.connect_ex((ip, port))
        if result == 0:
            service = COMMON_PORTS.get(port, "Unknown Service")
            results.append((ip, port, service))
            print(f"[OPEN] {ip}:{port} -> {service}")
    except:
        pass
    finally:
        sock.close()

def scan_ports(ip):
    print(f"\n[+] Scanning common ports on: {ip}\n")
    results = []
    threads = []

    for port in COMMON_PORTS.keys():
        t = threading.Thread(target=scan_port, args=(ip, port, results))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    if not results:
        print("[-] No common open ports found.")

    return results

# ---------------------------
# MODULE 4: HTTP SERVICE CHECK
# ---------------------------

def check_http(domain):
    urls = [f"http://{domain}", f"https://{domain}"]

    print("\n[+] Checking web services\n")

    for url in urls:
        try:
            r = requests.get(url, timeout=3)
            print(f"[WEB] {url} -> Status {r.status_code}")
        except:
            pass


def check_security_headers(domain):
    print(f"\n[+] Checking security headers for {domain}\n")

    try:
        r = requests.get(f"http://{domain}", timeout=3)
        headers = r.headers

        security_headers = [
            "X-Frame-Options",
            "Content-Security-Policy",
            "Strict-Transport-Security",
            "X-Content-Type-Options",
            "Referrer-Policy"
        ]

        for header in security_headers:
            if header in headers:
                print(f"[OK] {header} found")
            else:
                print(f"[MISSING] {header} not set")

    except:
        print("Could not check headers.")
        
def dns_records(domain):
    print(f"\n[+] DNS Records for {domain}\n")

    record_types = ["A", "MX", "TXT", "NS"]

    for record in record_types:
        try:
            answers = dns.resolver.resolve(domain, record)
            for r in answers:
                print(f"{record} -> {r.to_text()}")
        except:
            pass
        
COMMON_DIRS = [
    "admin", "login", "dashboard", "backup",
    "test", "dev", "uploads", "api", "config"
]

def directory_scan(domain):
    print(f"\n[+] Directory scan for {domain}\n")

    for d in COMMON_DIRS:
        url = f"http://{domain}/{d}"
        try:
            r = requests.get(url, timeout=2)
            if r.status_code in [200, 301, 302]:
                print(f"[FOUND] {url} -> {r.status_code}")
        except:
            pass
        
def detect_waf(domain):
    print(f"\n[+] Checking for WAF on {domain}\n")

    try:
        r = requests.get(f"http://{domain}", timeout=3)
        server = r.headers.get("Server", "")

        waf_signatures = ["cloudflare", "sucuri", "incapsula", "akamai"]

        for waf in waf_signatures:
            if waf in server.lower():
                print(f"[WAF DETECTED] {waf}")
                return

        print("[-] No obvious WAF detected")

    except:
        pass
    
def detect_technology(domain):
    print(f"\n[+] Detecting technology for {domain}\n")

    try:
        r = requests.get(f"http://{domain}", timeout=3)
        headers = r.headers

        if "Server" in headers:
            print("Server:", headers["Server"])

        if "X-Powered-By" in headers:
            print("Powered By:", headers["X-Powered-By"])

        if "wordpress" in r.text.lower():
            print("Possible CMS: WordPress")

        if "react" in r.text.lower():
            print("Possible Frontend: React")

    except:
        pass
    
BACKUP_FILES = [
    "backup.zip", "backup.tar", "backup.sql",
    "db.sql", "website.zip", "old.zip",
    ".env", ".git", "config.php.bak"
]

def backup_scan(domain):
    print(f"\n[+] Backup file scan for {domain}\n")

    for file in BACKUP_FILES:
        url = f"http://{domain}/{file}"
        try:
            r = requests.get(url, timeout=2)
            if r.status_code == 200:
                print(f"[FOUND BACKUP] {url}")
        except:
            pass
        


def whois_lookup(domain):
    print(f"\n[+] WHOIS Lookup for {domain}\n")

    try:
        w = whois.whois(domain)

        def clean(value):
            if isinstance(value, list):
                return value[0]
            return value

        print("Domain Name:", clean(w.domain_name))
        print("Registrar:", clean(w.registrar))
        print("Created:", clean(w.creation_date))
        print("Expires:", clean(w.expiration_date))
        print("Updated:", clean(w.updated_date))
        print("Name Servers:", w.name_servers)
        print("Emails:", w.emails)
        print("Org:", clean(w.org))
        print("Country:", clean(w.country))

    except Exception as e:
        print("WHOIS lookup failed:", e)

def ssl_info(domain):
    print(f"\n[+] SSL Info for {domain}\n")

    try:
        cert = ssl.get_server_certificate((domain, 443))
        print(cert[:300])
    except:
        print("No SSL or failed to fetch certificate")
    
def full_scan(domain):
    print("\n=========== FULL ATTACK SURFACE SCAN ===========")

    subdomains = find_subdomains(domain)
    dns_records(domain)

    for subdomain, ip in subdomains:
        scan_ports(ip)
        check_http(subdomain)
        check_security_headers(subdomain)
        directory_scan(subdomain)
        detect_waf(subdomain)

    detect_technology(domain)
    backup_scan(domain)
    ssl_info(domain)
    whois_lookup(domain)
    
def menu():
    print("\n===== ATTACK SURFACE TOOL =====")
    print("1. Full Scan")
    print("2. Subdomain Enumeration")
    print("3. Port Scan")
    print("4. DNS Records")
    print("5. Directory Scan")
    print("6. Security Headers Check")
    print("7. Technology Detection")
    print("8. SSL Certificate Info")
    print("9. WHOIS Lookup")
    print("10. WAF Detection")
    print("11. Backup Files Scan")
    print("0. Exit")


def main():
    print_banner()
    target = input("Enter target domain: ")

    while True:
        menu()
        choice = input("Select option: ")

        if choice == "1":
            full_scan(target)

        elif choice == "2":
            find_subdomains(target)

        elif choice == "3":
            ip = socket.gethostbyname(target)
            scan_ports(ip)

        elif choice == "4":
            dns_records(target)

        elif choice == "5":
            directory_scan(target)

        elif choice == "6":
            check_security_headers(target)

        elif choice == "7":
            detect_technology(target)

        elif choice == "8":
            ssl_info(target)

        elif choice == "9":
            whois_lookup(target)

        elif choice == "10":
            detect_waf(target)

        elif choice == "11":
            backup_scan(target)

        elif choice == "0":
            break

if __name__ == "__main__":
    main()
