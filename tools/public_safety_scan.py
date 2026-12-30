#!/usr/bin/env python3
"""Fail CI when public portfolio content looks unsafe to publish.

The rules are intentionally generic. Do not put real private/customer identifiers
into this scanner as deny-list entries: doing so would publish the identifiers.
"""

from __future__ import annotations

import ipaddress
import re
import sys
import subprocess
from urllib.parse import urlsplit
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".txt", ".sh", ".py", ".sql", ".yml", ".yaml", ".json"}
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__"}

EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@([A-Z0-9.-]+\.[A-Z]{2,})\b")
URL_RE = re.compile(r'(?i)\b(?:https?|ssh|smb|nfs|postgres(?:ql)?|ftp)://[^\s<>"\x27)\x60]+')
IPV6_RE = re.compile(r"(?<![0-9A-Za-z:])(?:[0-9a-fA-F]{0,4}:){2,}[0-9a-fA-F:]{0,39}(?![0-9A-Za-z:])")
PUBLIC_REPO_PATH = "/vas-pipilas/SIP-Homer-7-MVNO-Project---Public-Version"
IPV4_RE = re.compile(r"(?<![0-9.])(?:\d{1,3}\.){3}\d{1,3}(?![0-9.])")
SECRET_ASSIGNMENT_RE = re.compile(
    r"(?i)\b(password|passwd|token|secret|api[_-]?key|private[_-]?key)\b\s*[:=]\s*['\"]?[^\s'\"${}<]{6,}"
)
PRIVATE_KEY_RE = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")

ALLOWED_EMAIL_DOMAINS = {"example.com", "example.net", "example.org"}
ALLOWED_NETWORKS = [
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("2001:db8::/32"),
    ipaddress.ip_network("192.0.2.0/24"),       # TEST-NET-1
    ipaddress.ip_network("198.51.100.0/24"),    # TEST-NET-2
    ipaddress.ip_network("203.0.113.0/24"),     # TEST-NET-3
]


def iter_candidate_files():
    # In CI audit tracked content, including a file hidden in an ignored
    # directory. The clean-room review directory need not be a Git checkout.
    result = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=False,
    )
    if result.returncode == 0 and Path(result.stdout.strip()).resolve() == ROOT:
        listing = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        for name in listing.decode("utf-8").split("\0"):
            if name:
                yield ROOT / name
        return
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.is_file() or path.is_symlink():
            yield path


def reviewed_text_path(path: Path) -> bool:
    # Deliberately narrow for the curated showcase. No captures, logs,
    # archives, images, databases, environment files or opaque artifacts.
    return path.name in {"README", ".gitignore"} or path.suffix.lower() in TEXT_SUFFIXES


def allowed_url(value: str) -> bool:
    try:
        parts = urlsplit(value)
        if parts.username is not None or parts.password is not None:
            return False
        if parts.scheme != "https" or parts.port is not None or parts.query or parts.fragment:
            return False
        if parts.hostname in ALLOWED_EMAIL_DOMAINS:
            return True
        return (parts.hostname == "github.com" and
                (parts.path == PUBLIC_REPO_PATH or parts.path.startswith(PUBLIC_REPO_PATH + "/")))
    except ValueError:
        return False


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def allowed_ip(value: str) -> bool:
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        return False
    return any(ip in network for network in ALLOWED_NETWORKS)


def main() -> int:
    findings: list[str] = []

    for path in iter_candidate_files():
        rel = path.relative_to(ROOT)
        if path.is_symlink() or not path.is_file() or not reviewed_text_path(path):
            findings.append(f"{rel}: unsupported publication artifact")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(f"{rel}: non-UTF-8 content")
            continue
        if "\x00" in text:
            findings.append(f"{rel}: binary content")
            continue

        for match in URL_RE.finditer(text):
            if not allowed_url(match.group(0)):
                findings.append(f"{rel}:{line_number(text, match.start())}: unapproved URL")

        for match in EMAIL_RE.finditer(text):
            domain = match.group(1).lower()
            if domain not in ALLOWED_EMAIL_DOMAINS:
                findings.append(
                    f"{rel}:{line_number(text, match.start())}: non-example email domain"
                )

        for match in (*IPV4_RE.finditer(text), *IPV6_RE.finditer(text)):
            value = match.group(0)
            try:
                ipaddress.ip_address(value)
            except ValueError:
                continue
            if not allowed_ip(value):
                findings.append(
                    f"{rel}:{line_number(text, match.start())}: non-documentation IP address"
                )

        for match in PRIVATE_KEY_RE.finditer(text):
            findings.append(
                f"{rel}:{line_number(text, match.start())}: private-key material detected"
            )

        # The scanner's own regex/reporting strings necessarily contain the
        # words used by this rule. Keep scanning this file for IP/email/key
        # material, but do not ask the secret-assignment regex to parse itself.
        if rel == Path("tools/public_safety_scan.py"):
            continue

        # Ignore documentation prose such as "password: hidden" by requiring a
        # concrete literal of at least six non-placeholder characters.
        for match in SECRET_ASSIGNMENT_RE.finditer(text):
            snippet = match.group(0)
            if any(marker in snippet for marker in ("${", "<", ">", "example")):
                continue
            findings.append(
                f"{rel}:{line_number(text, match.start())}: possible literal secret assignment"
            )

    if findings:
        print("PUBLICATION SAFETY SCAN: FAILED")
        for finding in findings:
            print(f" - {finding}")
        return 1

    print("PUBLICATION SAFETY SCAN: PASS")
    print("No unapproved URLs, artifact types, non-example emails, non-documentation IPs, private keys or obvious literal secrets found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
