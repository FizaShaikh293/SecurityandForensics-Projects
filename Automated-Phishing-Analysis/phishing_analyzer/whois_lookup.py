
import whois
from datetime import datetime


def lookup_domain(domain):
    """
    Retrieve WHOIS registration information for a domain.
    """

    try:
        # Query WHOIS information
        domain_info = whois.whois(domain)

        if not domain_info:
            return {
                "domain": domain,
                "status": "No WHOIS information available"
            }

        # Helper function to handle dates
        def format_date(value):
            if isinstance(value, list):
                value = value[0] if value else None

            if isinstance(value, datetime):
                return value.strftime("%Y-%m-%d")

            return str(value) if value else "Not Available"

        # Extract domain information
        results = {
            "domain": domain,
            "registrar": domain_info.registrar or "Not Available",
            "creation_date": format_date(
                domain_info.creation_date
            ),
            "expiration_date": format_date(
                domain_info.expiration_date
            ),
            "name_servers": list(
                domain_info.name_servers or []
            ),
            "status": domain_info.status or "Not Available"
        }

        return results

    except Exception as error:
        return {
            "domain": domain,
            "error": str(error)
        }
