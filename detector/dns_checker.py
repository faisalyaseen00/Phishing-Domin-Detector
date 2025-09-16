import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

def resolve(domain):
    try:
        ip = socket.gethostbyname(domain)
        return (domain, ip)
    except socket.gaierror:
        return None

def get_live_domain_parallel(variants):
    live = {}
    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(resolve, domain) for domain in variants]
        for future in as_completed(futures):
            result = future.result()
            if result:
                domain, ip = result
                live[domain] = ip
    return live
