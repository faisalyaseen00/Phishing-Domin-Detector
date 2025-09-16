import ssl
import socket

def check_ssl_certificate(domain):
    ctx = ssl.create_default_context()
    info = {"issuer": "N/A", "valid": "No"}

    try:
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(3)
            s.connect((domain, 443))
            cert = s.getpeercert()
            info["issuer"] = cert["issuer"][0][0][1]
            info["valid"] = "Yes"
    except:
        pass

    return info
