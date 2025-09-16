from virustotal_python import Virustotal
import base64

vtotal = Virustotal(API_KEY="YOUR_VIRUSTOTAL_API_KEY")

# Encode URL to base64 format (VT requires this for lookup)
url = "http://example.com"
url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")

# Submit URL for scanning
submit_resp = vtotal.request("urls", params={"url": url}, method="POST")
scan_id = submit_resp.data['id']

# Get scan results
report = vtotal.request(f"analyses/{scan_id}")
stats = report.data["attributes"]["stats"]

print(f"Malicious: {stats['malicious']}, Suspicious: {stats['suspicious']}")
