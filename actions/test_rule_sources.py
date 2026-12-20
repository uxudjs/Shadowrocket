"""Offline checks for transport integrity and source syntax."""
import unittest
from contextlib import nullcontext
from http.client import IncompleteRead
from unittest.mock import Mock, patch

from rule_sources import fetch_lines_from_url, parse_source_lines


RULE = "DOMAIN,example.invalid"
COMMENTS = ["", "   ", "\ufeff# title", "; note", "! note",
            "[Adblock Plus 2.0]", "[Version 1]", "[Filter list]"]


def fetch(body, headers=None, status=200):
    response = Mock(status=status, headers=headers or {})
    if isinstance(body, Exception):
        response.read.side_effect = body
    else:
        response.read.return_value = body
    with patch("urllib.request.urlopen", return_value=nullcontext(response)):
        return fetch_lines_from_url("https://example.invalid/test.list")


class SourceTransportTest(unittest.TestCase):
    def test_optional_byte_length_bom_and_no_final_newline(self):
        body = ("\ufeff# 註解\r\n" + RULE).encode()
        for headers in ({}, {"Content-Length": str(len(body))}):
            with self.subTest(headers=headers):
                self.assertEqual(parse_source_lines(fetch(body, headers)), [RULE])

    def test_partial_response_even_if_last_rule_is_complete(self):
        body = RULE.encode()
        for status, headers in (
            (206, {}),
            (200, {"Content-Range": f"bytes 0-{len(body)-1}/100"}),
            (200, {"Content-Length": str(len(body) + 1)}),
            (200, {"Content-Length": "invalid"}),
        ):
            with self.subTest(status=status, headers=headers):
                with self.assertRaises((RuntimeError, ValueError)):
                    fetch(body, headers, status)

    def test_interrupted_read_invalid_utf8_and_blank_body(self):
        for body in (IncompleteRead(RULE.encode(), 10), b"# \xff\n" + RULE.encode(),
                     b"", b"\xef\xbb\xbf \r\n"):
            with self.subTest(body=body), self.assertRaises((RuntimeError, ValueError)):
                fetch(body)


class SourceSyntaxTest(unittest.TestCase):
    def test_existing_list_syntax_and_comments(self):
        rules = [
            "DOMAIN-SUFFIX,cn", "DOMAIN,example.invalid.", "DOMAIN-KEYWORD,-cn",
            "DOMAIN-KEYWORD,.tmall.com", "USER-AGENT,%E4%BC%81%E4%B8%9A*",
            "IP-CIDR,192.0.2.5/24,no-resolve", "IP-CIDR6,2001:db8::1/64",
            "IP-ASN,64500,no-resolve",
        ]
        self.assertEqual(parse_source_lines(COMMENTS + rules + [RULE + "  # note"]),
                         rules + [RULE])

    def test_empty_and_headers_only(self):
        for lines in ([], COMMENTS, ["\ufeff# Total rules: 0", "# note"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                parse_source_lines(lines)

    def test_declared_size_counts_duplicates_but_not_comments(self):
        for header in ("#TOTAL_LINES=2", "# Total rules: 2"):
            with self.subTest(header=header):
                lines = [header, RULE, "# note", RULE]
                self.assertEqual(parse_source_lines(lines), [RULE, RULE])
                with self.assertRaises(ValueError):
                    parse_source_lines(lines[:-1])

    def test_repeated_or_malformed_declared_size(self):
        for headers in (["#TOTAL_LINES=1", "# Total rules: 1"], ["#TOTAL_LINES=1x"],
                        ["# Total rules:"], ["# Total rules: 0"]):
            with self.subTest(headers=headers), self.assertRaises(ValueError):
                parse_source_lines(headers + [RULE])

    def test_one_bad_line_invalidates_otherwise_good_input(self):
        for line in (
            "<html>error,try later</html>", "Not a rule", "UNKNOWN,example.invalid",
            "DOMAIN,", "DOMAIN,invalid name", "DOMAIN,https://example.invalid",
            "DOMAIN-SUFFIX,example.invalid,no-resolve", "DOMAIN-KEYWORD,",
            "USER-AGENT,", "IP-ASN,0", "IP-ASN,4294967296", "IP-ASN,one",
            "IP-CIDR,192.0.2.1", "IP-CIDR,192.0.2.0/33", "IP-CIDR,::1/128",
            "IP-CIDR6,192.0.2.0/24", "IP-CIDR6,2001:db8::/129",
            "IP-CIDR,192.0.2.0/24,no-resol", "IP-ASN,64500,no-resolve,extra",
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse_source_lines([RULE, line])

    def test_ai_yaml_normalizes_quoted_and_plain_rules(self):
        lines = ["\ufeffpayload:", "  - 'domain, Example.INVALID' # note",
                 '  - "DOMAIN-SUFFIX,EXAMPLE.ORG"', "  - IP-ASN,64500,NO-RESOLVE"]
        self.assertEqual(parse_source_lines(lines, yaml_payload=True, ai=True),
                         [RULE, "DOMAIN-SUFFIX,example.org", "IP-ASN,64500,no-resolve"])

    def test_ai_rejects_empty_or_broken_payloads(self):
        for lines in (["payload:", "# empty"], ["- " + RULE],
                      ["payload:", RULE], ["payload:", "- " + RULE, "- 'DOMAIN,cut"],
                      ["payload:", "- USER-AGENT,Test*"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                parse_source_lines(lines, yaml_payload=True, ai=True)


if __name__ == "__main__":
    unittest.main()
