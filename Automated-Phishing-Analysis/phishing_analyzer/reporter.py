
import json
from pathlib import Path
from datetime import datetime, timezone


def generate_report(analysis_results, output_dir="reports"):
    """
    Generate TXT and JSON phishing investigation reports.
    """

    # Create reports directory if it doesn't exist
    report_directory = Path(output_dir)
    report_directory.mkdir(parents=True, exist_ok=True)

    # Generate unique timestamp
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    # Report filenames
    json_file = report_directory / f"phishing_report_{timestamp}.json"
    txt_file = report_directory / f"phishing_report_{timestamp}.txt"

    # Add report metadata
    report_data = {
        "report_generated": datetime.now(
            timezone.utc
        ).isoformat(),
        "project": "Automated Phishing Analysis Tool",
        "analysis": analysis_results
    }

    # Generate JSON report
    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(
            report_data,
            file,
            indent=4,
            default=str
        )

    # Generate readable TXT report
    with open(txt_file, "w", encoding="utf-8") as file:

        file.write("=" * 60 + "\n")
        file.write("       AUTOMATED PHISHING INVESTIGATION REPORT\n")
        file.write("=" * 60 + "\n\n")

        file.write(
            f"Generated: {report_data['report_generated']}\n\n"
        )

        for section, details in analysis_results.items():

            file.write("-" * 50 + "\n")
            file.write(f"{section.upper().replace('_', ' ')}\n")
            file.write("-" * 50 + "\n")

            if isinstance(details, (dict, list)):
                file.write(
                    json.dumps(details, indent=4, default=str)
                )
            else:
                file.write(str(details))

            file.write("\n\n")

        file.write("=" * 60 + "\n")
        file.write("             END OF INVESTIGATION REPORT\n")
        file.write("=" * 60 + "\n")

    return {
        "json_report": str(json_file),
        "text_report": str(txt_file)
    }
