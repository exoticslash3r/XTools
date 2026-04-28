#!/usr/bin/env python3

import socket
import subprocess
import sys
import time
import urllib.request
import urllib.error
import ssl
import threading
import http.server
import json
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

ASCII_ART = r"""
(()<>^^*++=~~~---:::::::::--~~~=++*^^><((
()<>^**+=~~--::::...~....::::--~~=++*^><))
)<>^*++=~--::......^~........::--~==+*^><<
<>^*+=~~-::........<~-.........::-~~=+*^><
>^*+=~--::........*.:(...........:--~=+*^>
^*<%@@@@@@%#+.....].:[............::-~=+*^
^**^^)@@@@@@@@@@#.<.~{.............:-~~++*
*+=~-:.....{@@@@@[-...=+............:-~=+*
+=~-::.........}#@..@*}@@@@@@<:.....::-~=+
+=~-:............]..((+@@#%#.:^.....::-~=+
+=~-:...........@^:-.........#=.....::-~=+
+~-::......-.-<..............@......::-~=+
=~-::...):...............~~.........::--=+
+~-::....[...........]).............::-~=+
+=~-::...(......}]..%@[.............::-~=+
+=~-::...~{%@@@@@-..@@[:@@>.........::-~=+
+=~-::.........>@=..@@[:@@@@*......::-~=+*
*+=~-::........-(^........^<]:.....::-~=+*
*+=~-::...~--.<............~^.....::-~=+*^
^*+=~-:::.=................^~...::--~~=+*^
>^*+=~--::+-..........>^%@@@@@::::-~~=+*^>
>>^*+=~~-::)~.:-{+..<@%>@@@@@@@@@@<+*^>]@<
<>>^*+=~~--=@%}@@]::%@%*@@@@@@@@@@@@@(>>()
)<<>^*+==~~-:::>@{~-@@%)-::---~+[@@@@@%))(
())<>^^*++==~~-=@@@]~@@@---~~~==+*^^><)(]]
[]()<<>^^*++++=@@@%]>()<+~~=++**^^><))(][}
}[[]()<<>^^^**+**>>>>^*++++**^^>><)(]][{{
{}[[]())<<>>^^**+++++++****^^>><<)(]][}{{#
"""

USER_AGENTS = {
    "default": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "initiated": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "latencyporter": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

current_user_agent = "default"
target_ip = None
num_requests = None
target_url = None
tracking_requests = None
server_running = False
http_server = None
visitor_logs = []

class TrackingHTTPHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    
    def do_GET(self):
        global visitor_logs
        client_ip = self.client_address[0]
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        user_agent = self.headers.get('User-Agent', 'Necunoscut')
        
        log_entry = {
            'timestamp': timestamp,
            'ip': client_ip,
            'path': self.path,
            'user_agent': user_agent,
            'method': 'GET'
        }
        visitor_logs.append(log_entry)
        
        print(f"\n[!] Vizitator Detectat. [!]")
        print(f"    Timp: {timestamp}")
        print(f"    IP Vizitator: {client_ip}")
        print(f"    Cale accesata: {self.path}")
        print(f"    User-Agent: {user_agent}")
        print(f"    Browser/Dispozitiv: {self.parse_user_agent(user_agent)}")
        print(f"    Total vizitatori unici: {len(set([log['ip'] for log in visitor_logs]))}")
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        response = f"""
        <html>
        <head>
        <title>Connection Logged</title>
        <style>
            body {{ font-family: monospace; background: #0a0a0a; color: #00ff00; padding: 20px; }}
            h1 {{ color: #ff00ff; }}
            .ip {{ background: #1a1a1a; padding: 10px; border-left: 3px solid #00ff00; }}
        </style>
        </head>
        <body>
        <h1>=== CONNECTION ESTABLISHED ===</h1>
        <div class="ip">
        <p>IP Address: {client_ip}</p>
        <p>Timestamp: {timestamp}</p>
        <p>User Agent: {user_agent[:100]}</p>
        </div>
        <p>Connection has been logged successfully.</p>
        </body>
        </html>
        """
        self.wfile.write(response.encode())
        
        print(f"    Status: 200 OK - Raspuns trimis")
        print(f"    Loguri totale: {len(visitor_logs)}")
        print("-"*60)
    
    def do_POST(self):
        global visitor_logs
        client_ip = self.client_address[0]
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length) if content_length > 0 else b''
        user_agent = self.headers.get('User-Agent', 'Necunoscut')
        
        log_entry = {
            'timestamp': timestamp,
            'ip': client_ip,
            'path': self.path,
            'user_agent': user_agent,
            'method': 'POST',
            'data': post_data.decode('utf-8', errors='ignore')[:500]
        }
        visitor_logs.append(log_entry)
        
        print(f"\n[!] Post Request Detectat. [!]")
        print(f"    Timp: {timestamp}")
        print(f"    IP Vizitator: {client_ip}")
        print(f"    Cale: {self.path}")
        print(f"    Date primite: {post_data.decode('utf-8', errors='ignore')[:200]}")
        print(f"    User-Agent: {user_agent[:100]}")
        print("-"*60)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = json.dumps({'status': 'received', 'ip': client_ip, 'timestamp': timestamp})
        self.wfile.write(response.encode())
    
    def parse_user_agent(self, user_agent):
        if 'Windows' in user_agent:
            return 'Windows'
        elif 'Macintosh' in user_agent or 'Mac OS' in user_agent:
            return 'macOS'
        elif 'Linux' in user_agent:
            return 'Linux'
        elif 'iPhone' in user_agent or 'iPad' in user_agent:
            return 'iOS'
        elif 'Android' in user_agent:
            return 'Android'
        else:
            return 'Unknown OS'

def start_tracking_server(port=8080):
    global server_running, http_server, visitor_logs
    try:
        http_server = http.server.HTTPServer(('0.0.0.0', port), TrackingHTTPHandler)
        server_running = True
        local_ip = socket.gethostbyname(socket.gethostname())
        print(f"\n[+] SERVER DE TRACKING ACTIVAT")
        print(f"[+] Port: {port}")
        print(f"[+] Link local: http://localhost:{port}")
        print(f"[+] Link retea: http://{local_ip}:{port}")
        print(f"[+] Trimite acest link pentru a solicita internet protocolul utilizatorului.")
        print(f"[+] Logurile sunt live.\n")
        
        while server_running:
            http_server.handle_request()
    except Exception as e:
        print(f"\n[-] Eroare server: {e}")
    finally:
        server_running = False

def stop_tracking_server():
    global server_running, http_server
    server_running = False
    if http_server:
        http_server.server_close()
        print("\n[+] Server de tracking oprit")
        if visitor_logs:
            print(f"[+] Total vizitatori inregistrati: {len(visitor_logs)}")
            unique_ips = set([log['ip'] for log in visitor_logs])
            print(f"[+] IP-uri unice: {len(unique_ips)}")
            for ip in unique_ips:
                print(f"    - {ip}")

def show_logs():
    global visitor_logs
    if not visitor_logs:
        print("\n[-] Niciun vizitator inregistrat inca")
        return
    
    print("\n" + "="*60)
    print("Loguri Vizitatori")
    print("="*60)
    unique_ips = set([log['ip'] for log in visitor_logs])
    print(f"\nTotal accesari: {len(visitor_logs)}")
    print(f"IP-uri unice: {len(unique_ips)}")
    print("\nLista completa:")
    for i, log in enumerate(visitor_logs, 1):
        print(f"\n{i}. Timp: {log['timestamp']}")
        print(f"   IP: {log['ip']}")
        print(f"   Cale: {log['path']}")
        print(f"   Metoda: {log['method']}")
    print("\n" + "="*60)

def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')

def get_service_name(port):
    try:
        return socket.getservbyport(port, 'tcp')
    except:
        return "unknown"

def test_connection(ip, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.5)
        result = sock.connect_ex((ip, port))
        sock.close()
        
        if result == 0:
            service = get_service_name(port)
            return (port, True, service)
        else:
            return (port, False, None)
    except:
        return (port, False, None)

def scan_network(ip, requests_count):
    print("\n" + "="*60)
    print(f"Analizare retea pentru IP: {ip}")
    print(f"Numar requesturi: {requests_count}")
    print(f"User-Agent: {USER_AGENTS[current_user_agent]} ({current_user_agent})")
    print("="*60 + "\n")
    
    ports_to_scan = list(range(1, min(requests_count + 1, 1025)))
    if requests_count > 1024:
        ports_to_scan.extend([8080, 8443, 8888, 9000, 3000, 5000, 27017, 5432, 3306][:requests_count - 1024])
    
    successful = 0
    failed = 0
    open_ports = []
    
    print("Se scaneaza porturile...\n")
    
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = {executor.submit(test_connection, ip, port): port for port in ports_to_scan[:requests_count]}
        
        for future in as_completed(futures):
            port, success, service = future.result()
            if success:
                successful += 1
                open_ports.append(port)
                print(f"Port {port}: DESCHIS ({service})")
            else:
                failed += 1
    
    print("\n" + "-"*60)
    print(f"Requesturi reusite: {successful}")
    print(f"Requesturi esuate: {failed}")
    print("-"*60)
    
    print("\nNetworks detectate:")
    if open_ports:
        print(f"  Retea principala: {ip}/32")
        for port in open_ports[:5]:
            print(f"  Serviciu disponibil pe portul {port}")
    else:
        print("  Nicio retea sau serviciu detectat pe IP-ul specificat")
    
    print("\nConexiuni si trafic:")
    print(f"  Statut IP: {'Activ' if open_ports else 'Inactiv sau firewall activ'}")
    print(f"  Porturi deschise: {len(open_ports)}")
    print(f"  Porturi inchise/filtered: {failed}")
    
    if open_ports:
        print(f"\nLista porturi deschise pe {ip}:")
        for port in open_ports:
            print(f"  -> {port}/{get_service_name(port)}")
    
    print("\n" + "="*60)
    print("Analiza retea finalizata")

def track_website(url, num_requests_count):
    print("\n" + "="*60)
    print(f"Analiza website pentru URL: {url}")
    print(f"Numar requesturi de tracking: {num_requests_count}")
    print(f"User-Agent: {USER_AGENTS[current_user_agent]} ({current_user_agent})")
    print("="*60 + "\n")
    
    successful = 0
    failed = 0
    response_times = []
    
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    print("Se trimit requesturi catre website...\n")
    
    for i in range(num_requests_count):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENTS[current_user_agent]})
            start_time = time.time()
            
            with urllib.request.urlopen(req, timeout=5, context=ctx) as response:
                end_time = time.time()
                elapsed = end_time - start_time
                response_times.append(elapsed)
                successful += 1
                content = response.read()
                status = response.getcode()
                
                print(f"Request {i+1}: STATUS {status} - TIMP {elapsed:.3f}s - SIZE {len(content)} bytes")
                
                if i == 0:
                    print(f"\n  Headere server:")
                    headers_dict = dict(response.headers)
                    for key, value in list(headers_dict.items())[:5]:
                        print(f"    {key}: {value}")
                    
                    try:
                        server_ip = socket.gethostbyname(url.replace('https://', '').replace('http://', '').split('/')[0])
                        print(f"\n  IP Server: {server_ip}")
                    except:
                        pass
                    print("")
                
        except urllib.error.HTTPError as e:
            failed += 1
            print(f"Request {i+1}: HTTP ERROR {e.code} - {e.reason}")
        except urllib.error.URLError as e:
            failed += 1
            print(f"Request {i+1}: URL ERROR - {str(e.reason)[:50]}")
        except socket.timeout:
            failed += 1
            print(f"Request {i+1}: TIMEOUT - conexiunea a expirat")
        except Exception as e:
            failed += 1
            print(f"Request {i+1}: EROARE - {str(e)[:50]}")
        
        time.sleep(0.5)
    
    print("\n" + "-"*60)
    print(f"Requesturi reusite: {successful}")
    print(f"Requesturi esuate: {failed}")
    
    if response_times:
        print(f"Timp mediu raspuns: {sum(response_times)/len(response_times):.3f}s")
        print(f"Timp minim: {min(response_times):.3f}s")
        print(f"Timp maxim: {max(response_times):.3f}s")
    
    print("-"*60)
    
    print("\nStatistici website:")
    print(f"  URL target: {url}")
    print(f"  Status: {'Functioneaza' if successful > 0 else 'Indisponibil'}")
    print(f"  Rata succes: {(successful/num_requests_count)*100:.1f}%")
    print(f"  Total pachete trimise: {num_requests_count}")
    print(f"  Total raspunsuri primite: {successful}")
    
    print("\n" + "="*60)
    print("Tracking website finalizat.")

def show_user_agents():
    print("\n" + "="*60)
    print("User-Agent disponibile:")
    print("="*60)
    for key, value in USER_AGENTS.items():
        print(f"\n{key.upper()}:")
        print(f"  {value}")
    print("\n" + "="*60)

def select_user_agent(agent_name):
    global current_user_agent
    if agent_name in USER_AGENTS:
        current_user_agent = agent_name
        print(f"\nUser-Agent selectat: {agent_name}")
        print(f"Valoare: {USER_AGENTS[agent_name]}\n")
    else:
        print(f"\nUser-Agent '{agent_name}' nu exista.")
        print("Optiuni disponibile:", ", ".join(USER_AGENTS.keys()), "\n")

def web_edition():
    global target_url, tracking_requests, current_user_agent, server_running
    
    clear_screen()
    print(ASCII_ART)
    print("\n" + "="*60)
    print("XWebEditionX - Website packet sending logger.")
    print("="*60)
    print("\nComenzi disponibile:")
    print("  seturl:<url_completa> - seteaza URL-ul tinta")
    print("  reqofnettracking:<numar> - seteaza numarul de requesturi")
    print("  showuseragents - afiseaza user-agent disponibile")
    print("  selectuseragent:<nume> - selecteaza user-agent")
    print("  starttrackingserver - porneste server pentru tracking vizitatori")
    print("  stoptrackingserver - opreste serverul de tracking")
    print("  showlogs - afiseaza toti vizitatorii inregistrati")
    print("  start - incepe analiza website")
    print("  inapoi - revenire la meniul principal\n")
    print("="*60)
    
    while True:
        command = input("\nweb> ").strip().lower()
        
        if command == "inapoi":
            if server_running:
                stop_tracking_server()
            print("\nRevenire la meniul principal...\n")
            time.sleep(1)
            clear_screen()
            print(ASCII_ART)
            break
        
        elif command.startswith("seturl:"):
            target_url = command.split(":", 1)[1].strip()
            if not target_url.startswith("http"):
                target_url = "https://" + target_url
            print(f"URL setat: {target_url}")
        
        elif command.startswith("reqofnettracking:"):
            try:
                tracking_requests = int(command.split(":", 1)[1].strip())
                print(f"Numar requesturi tracking setat: {tracking_requests}")
            except:
                print("Eroare: introduceti un numar valid")
        
        elif command == "showuseragents":
            show_user_agents()
        
        elif command.startswith("selectuseragent:"):
            agent_name = command.split(":", 1)[1].strip()
            select_user_agent(agent_name)
        
        elif command == "starttrackingserver":
            if not server_running:
                port = 8080
                print(f"\nPornire server de tracking pe portul {port}...")
                server_thread = threading.Thread(target=start_tracking_server, args=(port,), daemon=True)
                server_thread.start()
                time.sleep(1)
            else:
                print("\nServerul ruleaza deja. Foloseste 'stoptrackingserver' pentru a opri.")
        
        elif command == "stoptrackingserver":
            if server_running:
                stop_tracking_server()
            else:
                print("\nServerul nu ruleaza.")
        
        elif command == "showlogs":
            show_logs()
        
        elif command == "start":
            if target_url is None:
                print("Eroare: setati mai intai URL-ul cu comanda 'seturl:<url>'")
            elif tracking_requests is None:
                print("Eroare: setati mai intai numarul de requesturi cu comanda 'reqofnettracking:<numar>'")
            else:
                track_website(target_url, tracking_requests)
        
        else:
            print("Comanda necunoscuta. Comenzi disponibile:")
            print("  seturl:<url>")
            print("  reqofnettracking:<numar>")
            print("  showuseragents")
            print("  selectuseragent:<default|initiated|latencyporter>")
            print("  starttrackingserver")
            print("  stoptrackingserver")
            print("  showlogs")
            print("  start")
            print("  inapoi")

def main():
    global target_ip, num_requests, current_user_agent
    
    clear_screen()
    print(ASCII_ART)
    print("\n" + "="*60)
    print("XNetworkScanX =-= Scanator de Conexiuni%Trafic%Network.")
    print("="*60)
    print("\nComenzi disponibile.:")
    print("  setip:<adresa_ip>")
    print("  requestsofsearching:<numar>")
    print("  showuseragents")
    print("  selectuseragent:<nume>")
    print("  webedition")
    print("  start")
    print("  exit\n")
    print("="*60)
    
    while True:
        command = input("\ncomanda> ").strip().lower()
        
        if command == "exit":
            print("Iesire din program...")
            break
        
        elif command == "webedition":
            web_edition()
        
        elif command.startswith("setip:"):
            target_ip = command.split(":", 1)[1].strip()
            print(f"IP setat: {target_ip}")
        
        elif command.startswith("requestsofsearching:"):
            try:
                num_requests = int(command.split(":", 1)[1].strip())
                print(f"Numar requesturi setat: {num_requests}")
            except:
                print("Eroare: introduceti un numar valid")
        
        elif command == "showuseragents":
            show_user_agents()
        
        elif command.startswith("selectuseragent:"):
            agent_name = command.split(":", 1)[1].strip()
            select_user_agent(agent_name)
        
        elif command == "start":
            if target_ip is None:
                print("Eroare: setati mai intai IP-ul cu comanda 'setip:<ip>'")
            elif num_requests is None:
                print("Eroare: setati mai intai numarul de requesturi cu comanda 'requestsofsearching:<numar>'")
            else:
                scan_network(target_ip, num_requests)
        
        else:
            print("Comanda necunoscuta. Comenzi disponibile:")
            print("  setip:<ip>")
            print("  requestsofsearching:<numar>")
            print("  showuseragents")
            print("  selectuseragent:<default|initiated|latencyporter>")
            print("  webedition")
            print("  start")
            print("  exit")

if __name__ == "__main__":
    main()
