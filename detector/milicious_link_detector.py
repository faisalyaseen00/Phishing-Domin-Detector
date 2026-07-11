from virustotal_python import Virustotal
import base64
import os
from typing import Dict, Any


def scan_url_with_virustotal(url: str) -> Dict[str, Any]:
    """
    Submit a URL to VirusTotal and return the analysis summary.

    Args:
        url (str): The URL to analyze.

    Returns:
        dict: {
            "malicious": int,
            "suspicious": int,
            "harmless": int,
            "undetected": int,
            "timeout": int,
            "scan_id": str,
        }

    Raises:
        RuntimeError: If API key is missing or VT API call fails.
    """
    api_key = os.environ.get("VIRUSTOTAL_API_KEY")
    if not api_key:
        raise RuntimeError("VIRUSTOTAL_API_KEY is not set in environment.")

    vtotal = Virustotal(API_KEY=api_key)

    # Submit URL for scanning
    submit_resp = vtotal.request("urls", params={"url": url}, method="POST")
    scan_id = submit_resp.data["id"]

    # Fetch analysis results
    report = vtotal.request(f"analyses/{scan_id}")
    stats = report.data["attributes"]["stats"]

    return {
        "malicious": int(stats.get("malicious", 0)),
        "suspicious": int(stats.get("suspicious", 0)),
        "harmless": int(stats.get("harmless", 0)),
        "undetected": int(stats.get("undetected", 0)),
        "timeout": int(stats.get("timeout", 0)),
        "scan_id": scan_id,
    }


__all__ = ["scan_url_with_virustotal"]
