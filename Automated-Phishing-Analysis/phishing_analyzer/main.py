
import argparse
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from phishing_analyzer.email_parser import parse_email
from phishing_analyzer.url_extractor import extract_urls
from phishing_analyzer.risk_scoring import calculate_risk_score
from phishing_analyzer.reporter import generate_report


console = Console()

# Reserved domains used for documentation and testing.
RESERVED_SUFFIXES = (".test", ".example", ".invalid", ".localhost")


def is_reserved_domain(domain):
    """Check whether a domain is reserved for testing."""
    domain = (domain or "").lower().rstrip(".")

    return (
        domain in ("example.com", "example.net", "example.org")
        or any(domain.endswith(suffix) for suffix in RESERVED_SUFFIXES)
    )


def get_email_body(email_data):
    """Combine extracted plain-text and HTML email bodies."""
    return (
        email_data.get("plain_body", "")
        + "\n"
        + email_data.get("html_body", "")
    )


def calculate_domain_age(domain_info):
    """Calculate domain age in days from WHOIS creation date."""
    creation_date = domain_info.get("creation_date")

    if not creation_date or creation_date == "Not Available":
        return None

    if isinstance(creation_date, list):
        creation_date = creation_date[0] if creation_date else None

    if isinstance(creation_date, str):
        try:
            creation_date = datetime.fromisoformat(
                creation_date.replace("Z", "+00:00")
            )
        except ValueError:
            return None

    if not isinstance(creation_date, datetime):
        return None

    if creation_date.tzinfo is None:
        creation_date = creation_date.replace(tzinfo=timezone.utc)

    age = datetime.now(timezone.utc) - creation_date
    return max(age.days, 0)


def analyse_email(file_path, online_lookups=False):
    """Run the phishing email investigation workflow."""

    console.print("\n[bold cyan]Starting phishing investigation...[/bold cyan]")

    # 1. Parse email
    email_data = parse_email(file_path)

    # 2. Extract URLs
    email_body = get_email_body(email_data)
    urls = extract_urls(email_body)

    # Remove duplicate URLs
    unique_urls = []
    seen_urls = set()

    for item in urls:
        if item["url"] not in seen_urls:
            unique_urls.append(item)
            seen_urls.add(item["url"])

    url_results = []
    domain_results = []
    whois_results = []
    domain_ages = []

    # 3. Optional external intelligence lookups
    if online_lookups:
        from phishing_analyzer.virustotal import (
            lookup_url,
            lookup_domain as vt_lookup_domain
        )
        from phishing_analyzer.whois_lookup import (
            lookup_domain as whois_lookup_domain
        )

        for item in unique_urls:
            domain = item.get("domain")

            if is_reserved_domain(domain):
                console.print(
                    f"[yellow]Skipping reserved test domain: {domain}[/yellow]"
                )
                url_results.append({
                    "url": item["url"],
                    "error": "Reserved test domain; external lookup skipped"
                })
                domain_results.append({
                    "domain": domain,
                    "error": "Reserved test domain; external lookup skipped"
                })
                continue

            console.print(f"[cyan]Checking URL: {item['url']}[/cyan]")

            url_results.append(lookup_url(item["url"]))

            console.print(f"[cyan]Checking domain: {domain}[/cyan]")

            domain_result = vt_lookup_domain(domain)
            domain_results.append(domain_result)

            whois_result = whois_lookup_domain(domain)
            whois_results.append(whois_result)

            age = calculate_domain_age(whois_result)

            if age is not None:
                domain_ages.append(age)

    else:
        console.print(
            "[yellow]Offline mode: external lookups disabled.[/yellow]"
        )

    # 4. Calculate risk score
    domain_age_days = min(domain_ages) if domain_ages else None

    risk_assessment = calculate_risk_score(
        authentication=email_data["authentication"],
        url_results=url_results,
        domain_results=domain_results,
        domain_age_days=domain_age_days,
        online_lookups=online_lookups
    )

    # 5. Organise investigation results
    analysis_results = {
        "email_details": {
            "sender": email_data["sender"],
            "recipient": email_data["recipient"],
            "subject": email_data["subject"],
            "date": email_data["date"],
            "return_path": email_data["return_path"],
            "message_id": email_data["message_id"]
        },
        "email_authentication": email_data["authentication"],
        "sender_ips": email_data["sender_ips"],
        "extracted_urls": unique_urls,
        "virustotal_url_results": url_results,
        "virustotal_domain_results": domain_results,
        "whois_results": whois_results,
        "risk_assessment": risk_assessment
    }

    # 6. Display summary
    console.print(
        Panel(
            f"[bold]Subject:[/bold] {email_data['subject']}\n"
            f"[bold]Sender:[/bold] {email_data['sender']}\n"
            f"[bold]Extracted URLs:[/bold] {len(unique_urls)}\n"
            f"[bold]Risk Score:[/bold] {risk_assessment['risk_score']}/100\n"
            f"[bold]Risk Level:[/bold] {risk_assessment['risk_level']}\n"
            f"[bold]Lookup Status:[/bold] {risk_assessment['lookup_status']}",
            title="Phishing Investigation Summary",
            border_style="cyan"
        )
    )

    if unique_urls:
        table = Table(title="Extracted URLs")
        table.add_column("URL", style="cyan")
        table.add_column("Domain", style="yellow")
        table.add_column("Protocol")

        for item in unique_urls:
            table.add_row(
                item["url"],
                item["domain"] or "Unknown",
                item["scheme"]
            )

        console.print(table)

    # 7. Generate reports
    report_paths = generate_report(analysis_results)

    console.print("\n[green]Investigation reports generated:[/green]")
    console.print(f"JSON: {report_paths['json_report']}")
    console.print(f"TXT:  {report_paths['text_report']}")

    return analysis_results


def main():
    parser = argparse.ArgumentParser(
        description="Automated Phishing Analysis Tool"
    )

    parser.add_argument(
        "email_file",
        help="Path to the .eml file to analyse"
    )

    parser.add_argument(
        "--online-lookups",
        action="store_true",
        help="Enable VirusTotal and WHOIS lookups"
    )

    args = parser.parse_args()

    try:
        analyse_email(
            args.email_file,
            online_lookups=args.online_lookups
        )

    except FileNotFoundError as error:
        console.print(f"[red]Error: {error}[/red]")

    except Exception as error:
        console.print(f"[red]Investigation failed: {error}[/red]")


if __name__ == "__main__":
    main()
