
import re
from urllib.parse import urlparse


def extract_urls(email_text):
    """
    Extract URLs from email text and identify their domains.
    """

    # Find URLs beginning with HTTP or HTTPS
    url_pattern = r'https?://[^\s<>"\']+'

    extracted_urls = re.findall(
        url_pattern,
        email_text,
        re.IGNORECASE
    )

    results = []

    for url in extracted_urls:

        # Remove common punctuation at the end of URLs
        url = url.rstrip(".,;:!?)]}")

        # Extract domain information
        parsed_url = urlparse(url)

        domain = parsed_url.hostname

        results.append({
            "url": url,
            "domain": domain,
            "scheme": parsed_url.scheme
        })

    return results
