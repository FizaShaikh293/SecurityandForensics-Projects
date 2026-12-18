
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from pathlib import Path
import re


def parse_email(file_path):
    """Parse email headers and extract plain-text and HTML bodies."""

    email_path = Path(file_path)

    if not email_path.exists():
        raise FileNotFoundError(f"Email file not found: {file_path}")

    with email_path.open("rb") as email_file:
        message = BytesParser(policy=policy.default).parse(email_file)

    # Basic email headers
    sender = parseaddr(message.get("From", ""))[1]
    recipient = parseaddr(message.get("To", ""))[1]

    subject = message.get("Subject", "No Subject")
    date = message.get("Date", "Unknown")
    return_path = message.get("Return-Path", "Unknown")
    message_id = message.get("Message-ID", "Unknown")

    # Received headers and IP addresses
    received_headers = message.get_all("Received", [])
    ip_pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"

    sender_ips = []

    for header in received_headers:
        sender_ips.extend(re.findall(ip_pattern, str(header)))

    # Authentication results
    authentication_header = " ".join(
        str(header)
        for header in message.get_all("Authentication-Results", [])
    ).lower()

    spf_match = re.search(r"\bspf\s*=\s*([a-z0-9_-]+)", authentication_header)
    dkim_match = re.search(r"\bdkim\s*=\s*([a-z0-9_-]+)", authentication_header)
    dmarc_match = re.search(r"\bdmarc\s*=\s*([a-z0-9_-]+)", authentication_header)

    # Extract email body
    plain_body = []
    html_body = []

    for part in message.walk():
        if part.get_content_disposition() == "attachment":
            continue

        content_type = part.get_content_type()

        if content_type not in ("text/plain", "text/html"):
            continue

        try:
            content = part.get_content()
        except (UnicodeDecodeError, LookupError):
            continue

        if content_type == "text/plain":
            plain_body.append(str(content))
        elif content_type == "text/html":
            html_body.append(str(content))

    # Organise extracted information
    email_data = {
        "sender": sender,
        "recipient": recipient,
        "subject": str(subject),
        "date": str(date),
        "return_path": str(return_path),
        "message_id": str(message_id),
        "received_headers": [str(header) for header in received_headers],
        "sender_ips": list(dict.fromkeys(sender_ips)),
        "authentication": {
            "spf": spf_match.group(1) if spf_match else "Not Found",
            "dkim": dkim_match.group(1) if dkim_match else "Not Found",
            "dmarc": dmarc_match.group(1) if dmarc_match else "Not Found"
        },
        "plain_body": "\n".join(plain_body),
        "html_body": "\n".join(html_body)
    }

    return email_data
