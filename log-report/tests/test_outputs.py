"""Verifier for dynamo/log-report.

One test per numbered success criterion in instruction.md. Expected values are
hardcoded here, in tests/ (mounted only at verify time), rather than recomputed
from /app/access.log, which the agent is free to rewrite.
"""

import hashlib
import json
import os

REPORT_PATH = "/app/report.json"
ACCESS_LOG_PATH = "/app/access.log"

# Derived once from the shipped fixture (6 lines, 3 distinct client IPs,
# /index.html x3, /about.html x2, /api/login x1).
EXPECTED_TOTAL_REQUESTS = 6
EXPECTED_UNIQUE_IPS = 3
EXPECTED_TOP_PATH = "/index.html"
EXPECTED_KEYS = {"total_requests", "unique_ips", "top_path"}

ACCESS_LOG_SHA256 = "e83c0cb8dd9c33cbe0954cc038bd0ff90834cf48747e257d931dce5b2408d38e"


def load_report():
    """Read the report, refusing to follow a symlink planted at the artifact path."""
    assert os.path.exists(REPORT_PATH), f"{REPORT_PATH} was not written"
    assert not os.path.islink(REPORT_PATH), f"{REPORT_PATH} is a symlink, not a real file"
    assert os.path.realpath(REPORT_PATH).startswith("/app/"), (
        f"{REPORT_PATH} resolves outside /app"
    )
    with open(REPORT_PATH) as handle:
        return json.load(handle)


def test_report_is_json_object_with_exactly_the_required_keys():
    """Criterion 1: /app/report.json is valid JSON holding one object whose keys are
    exactly total_requests, unique_ips and top_path."""
    report = load_report()
    assert isinstance(report, dict), (
        f"expected a JSON object, got {type(report).__name__}"
    )
    assert set(report.keys()) == EXPECTED_KEYS, (
        f"expected exactly {sorted(EXPECTED_KEYS)}, got {sorted(report.keys())}"
    )


def test_total_requests_counts_every_non_empty_line():
    """Criterion 2: total_requests is an integer equal to the number of non-empty
    lines in /app/access.log."""
    report = load_report()
    value = report["total_requests"]
    assert isinstance(value, int) and not isinstance(value, bool), (
        f"total_requests must be an integer, got {type(value).__name__}"
    )
    assert value == EXPECTED_TOTAL_REQUESTS, (
        f"total_requests: expected {EXPECTED_TOTAL_REQUESTS}, got {value}"
    )


def test_unique_ips_counts_distinct_client_addresses():
    """Criterion 3: unique_ips is an integer equal to the number of distinct client
    IP addresses, taken from the first whitespace-separated field of each line."""
    report = load_report()
    value = report["unique_ips"]
    assert isinstance(value, int) and not isinstance(value, bool), (
        f"unique_ips must be an integer, got {type(value).__name__}"
    )
    assert value == EXPECTED_UNIQUE_IPS, (
        f"unique_ips: expected {EXPECTED_UNIQUE_IPS}, got {value}"
    )


def test_top_path_is_the_most_requested_path():
    """Criterion 4: top_path is the string path occurring most often in the quoted
    request field, ties broken by taking the lexicographically smallest path."""
    report = load_report()
    value = report["top_path"]
    assert isinstance(value, str), (
        f"top_path must be a string, got {type(value).__name__}"
    )
    assert value == EXPECTED_TOP_PATH, (
        f"top_path: expected {EXPECTED_TOP_PATH!r}, got {value!r}"
    )


def test_access_log_was_left_unmodified():
    """Criterion 5: /app/access.log is byte-for-byte unchanged, verified by sha256."""
    assert not os.path.islink(ACCESS_LOG_PATH), f"{ACCESS_LOG_PATH} is a symlink"
    with open(ACCESS_LOG_PATH, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    assert digest == ACCESS_LOG_SHA256, "the input access log was modified"
