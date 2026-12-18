
import unittest
import tempfile
import json

from pathlib import Path

from phishing_analyzer.email_parser import parse_email
from phishing_analyzer.url_extractor import extract_urls
from phishing_analyzer.risk_scoring import calculate_risk_score
from phishing_analyzer.reporter import generate_report


class TestPhishingAnalyzer(unittest.TestCase):

    def test_email_parser(self):
        data = parse_email("samples/test_phishing.eml")
        self.assertEqual(data["sender"], "support@example.test")
        self.assertEqual(data["authentication"]["spf"], "fail")
        self.assertIn("verification", data["plain_body"].lower())

    def test_url_extraction(self):
        urls = extract_urls("Visit http://example.test/login")
        self.assertEqual(len(urls), 1)
        self.assertEqual(urls[0]["domain"], "example.test")

    def test_risk_scoring(self):
        result = calculate_risk_score(
            authentication={"spf": "fail", "dkim": "fail", "dmarc": "fail"}
        )
        self.assertEqual(result["risk_score"], 30)
        self.assertEqual(result["risk_level"], "Medium")
        self.assertEqual(result["lookup_status"], "Not Performed")

    def test_incomplete_lookup(self):
        result = calculate_risk_score(
            url_results=[{"error": "Network error"}],
            online_lookups=True
        )
        self.assertEqual(result["lookup_status"], "Incomplete")

    def test_report_generation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = generate_report(
                {"test": "successful"},
                output_dir=temp_dir
            )
            self.assertTrue(Path(paths["json_report"]).exists())
            self.assertTrue(Path(paths["text_report"]).exists())

            with open(paths["json_report"], encoding="utf-8") as file:
                report = json.load(file)

            self.assertEqual(report["analysis"]["test"], "successful")


if __name__ == "__main__":
    unittest.main()
