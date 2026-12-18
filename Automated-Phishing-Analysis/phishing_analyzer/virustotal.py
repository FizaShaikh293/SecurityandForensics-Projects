
import os
import re
import base64
import requests

from dotenv import load_dotenv
from urllib.parse import quote, urlsplit


# Load API configuration
load_dotenv()

VT_API_KEY = os.getenv("VT_API_KEY")
BASE_URL = "https://www.virustotal.com/api/v3"


def lookup_domain(domain):
    """Retrieve domain reputation from VirusTotal."""

    if not VT_API_KEY:
        return {"error": "API key not configured"}

    domain = domain.strip().lower().rstrip(".")

    if not re.fullmatch(
        r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
        domain
    ):
        return {"error": "Invalid domain format"}

    endpoint = f"{BASE_URL}/domains/{quote(domain, safe='.-')}"

    headers = {
        "x-apikey": VT_API_KEY,
        "accept": "application/json"
    }

    try:
        response = requests.get(
            endpoint,
            headers=headers,
            timeout=20
        )
        response.raise_for_status()

        data = response.json()
        attributes = data.get("data", {}).get("attributes", {})
        stats = attributes.get("last_analysis_stats", {})

        return {
            "domain": domain,
            "reputation": attributes.get("reputation", "Not Available"),
            "malicious": stats.get("malicious", 0),
            "suspicious": stats.get("suspicious", 0),
            "harmless": stats.get("harmless", 0),
            "undetected": stats.get("undetected", 0),
            "timeout": stats.get("timeout", 0),
            "last_analysis_date": attributes.get(
                "last_analysis_date", "Not Available"
            ),
            "categories": attributes.get("categories", {})
        }

    except requests.exceptions.HTTPError as error:
        code = error.response.status_code
        return {"domain": domain, "error": f"HTTP error: {code}"}

    except requests.exceptions.Timeout:
        return {"domain": domain, "error": "Request timed out"}

    except requests.exceptions.RequestException:
        return {"domain": domain, "error": "Network error"}

    except ValueError:
        return {"domain": domain, "error": "Invalid JSON response"}


def lookup_url(url_to_check):
    """Retrieve URL reputation from VirusTotal."""

    if not VT_API_KEY:
        return {"error": "API key not configured"}

    url_to_check = url_to_check.strip()

    parsed = urlsplit(url_to_check)

    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
    ):
        return {"error": "Invalid URL format"}

    # Generate VirusTotal URL identifier
    url_id = base64.urlsafe_b64encode(
        url_to_check.encode("utf-8")
    ).decode("ascii").rstrip("=")

    endpoint = f"{BASE_URL}/urls/{url_id}"

    headers = {
        "x-apikey": VT_API_KEY,
        "accept": "application/json"
    }

    try:
        response = requests.get(
            endpoint,
            headers=headers,
            timeout=20
        )
        response.raise_for_status()

        data = response.json()
        attributes = data.get("data", {}).get("attributes", {})
        stats = attributes.get("last_analysis_stats", {})

        return {
            "url": url_to_check,
            "malicious": stats.get("malicious", 0),
            "suspicious": stats.get("suspicious", 0),
            "harmless": stats.get("harmless", 0),
            "undetected": stats.get("undetected", 0),
            "reputation": attributes.get(
                "reputation", "Not Available"
            )
        }

    except requests.exceptions.HTTPError as error:
        code = error.response.status_code
        return {"url": url_to_check, "error": f"HTTP error: {code}"}

    except requests.exceptions.Timeout:
        return {"url": url_to_check, "error": "Request timed out"}

    except requests.exceptions.RequestException:
        return {"url": url_to_check, "error": "Network error"}

    except ValueError:
        return {"url": url_to_check, "error": "Invalid JSON response"}
