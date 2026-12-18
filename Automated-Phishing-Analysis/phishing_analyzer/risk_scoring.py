
from urllib.parse import urlsplit


def calculate_risk_score(
    authentication=None,
    url_results=None,
    domain_results=None,
    domain_age_days=None,
    online_lookups=False
):
    """Calculate an explainable phishing risk score."""

    score = 0
    findings = []
    lookup_incomplete = False
    lookup_attempted = False

    authentication = authentication or {}
    url_results = url_results or []
    domain_results = domain_results or []

    # 1. Email authentication checks
    for method in ("spf", "dkim", "dmarc"):
        status = authentication.get(method, "Not Found")

        if status == "fail":
            score += 10
            findings.append(
                f"{method.upper()} authentication failed"
            )

    # 2. Collect reputation results by domain.
    # This prevents URL and domain reports from
    # adding the same reputation penalty twice.

    domain_scores = {}

    def process_reputation_result(result, indicator_type):
        nonlocal lookup_incomplete, lookup_attempted

        lookup_attempted = True

        if "error" in result:
            lookup_incomplete = True
            findings.append(
                f"{indicator_type} reputation lookup unavailable"
            )
            return

        if "malicious" not in result or "suspicious" not in result:
            lookup_incomplete = True
            findings.append(
                f"{indicator_type} reputation data incomplete"
            )
            return

        malicious = result["malicious"]
        suspicious = result["suspicious"]

        if not isinstance(malicious, (int, float)):
            lookup_incomplete = True
            findings.append(
                f"{indicator_type} malicious count invalid"
            )
            return

        if not isinstance(suspicious, (int, float)):
            lookup_incomplete = True
            findings.append(
                f"{indicator_type} suspicious count invalid"
            )
            return

        if malicious < 0 or suspicious < 0:
            lookup_incomplete = True
            findings.append(
                f"{indicator_type} detection count invalid"
            )
            return

        # Determine the domain associated with the result.
        if indicator_type == "URL":
            domain = urlsplit(result.get("url", "")).hostname
        else:
            domain = result.get("domain")

        domain = (domain or "").lower().rstrip(".")

        # Use the URL itself as a fallback identifier.
        indicator = domain or result.get("url", "unknown")

        reputation_score = 0

        if malicious > 0:
            reputation_score += 30

        if suspicious > 0:
            reputation_score += 10

        # Keep the highest score for each domain.
        domain_scores[indicator] = max(
            domain_scores.get(indicator, 0),
            reputation_score
        )

        if malicious > 0:
            findings.append(
                f"{indicator_type} has {malicious} malicious detections"
            )

        if suspicious > 0:
            findings.append(
                f"{indicator_type} has {suspicious} suspicious detections"
            )

    # 3. Process URL results
    for result in url_results:
        process_reputation_result(result, "URL")

    # 4. Process domain results
    for result in domain_results:
        process_reputation_result(result, "Domain")

    # Add reputation scores without double-counting
    score += sum(domain_scores.values())

    # 5. Domain age check
    if domain_age_days is not None:
        if domain_age_days < 0:
            findings.append("Invalid domain age supplied")
            lookup_incomplete = True
        elif domain_age_days < 30:
            score += 15
            findings.append(
                "Domain registered less than 30 days ago"
            )
        elif domain_age_days < 90:
            score += 10
            findings.append(
                "Domain registered less than 90 days ago"
            )

    # 6. Keep score between 0 and 100
    score = min(score, 100)

    # 7. Risk classification
    if score >= 80:
        risk_level = "Critical"
    elif score >= 60:
        risk_level = "High"
    elif score >= 30:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # 8. Lookup status
    if not online_lookups:
        lookup_status = "Not Performed"
    elif lookup_incomplete or not lookup_attempted:
        lookup_status = "Incomplete"
    else:
        lookup_status = "Complete"

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "lookup_status": lookup_status,
        "findings": findings
    }
