"""Negative controls exercise the publication scanner with invented data."""

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import public_safety_scan as scanner


class ScannerTests(unittest.TestCase):
    def run_scan(self, name, contents):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(contents)
            with patch.object(scanner, "ROOT", root), contextlib.redirect_stdout(io.StringIO()):
                return scanner.main()

    def test_allowed_documentation_content(self):
        self.assertEqual(self.run_scan("sample.md", b"192.0.2.4 2001:db8::4 engineer@example.net"), 0)

    def test_non_documentation_addresses(self):
        for text in (".".join(("10", "0", "0", "9")), ":".join(("fd12", "", "7"))):
            self.assertEqual(self.run_scan("sample.md", text.encode()), 1)

    def test_non_example_domain_and_unapproved_url(self):
        for text in ("user" + "@" + "fictional.invalid", "https:" + "//fictional.invalid"):
            self.assertEqual(self.run_scan("sample.md", text.encode()), 1)

    def test_literal_assignment_and_private_key_marker(self):
        for text in ("token" + "=" + "synthetic-not-a-credential", "-----BEGIN " + "PRIVATE KEY-----"):
            self.assertEqual(self.run_scan("sample.md", text.encode()), 1)

    def test_opaque_or_non_text_artifact(self):
        self.assertEqual(self.run_scan("sample.pcap", b"synthetic"), 1)
        self.assertEqual(self.run_scan("sample.md", bytes([0])), 1)
        self.assertEqual(self.run_scan("sample.md", bytes([255])), 1)

    def test_tracked_hidden_artifact_is_not_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", directory], check=True)
            file = root / "__pycache__" / "sample.bin"
            file.parent.mkdir()
            file.write_bytes(b"synthetic")
            subprocess.run(["git", "-C", directory, "add", "-f", str(file)], check=True)
            with patch.object(scanner, "ROOT", root), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(scanner.main(), 1)


if __name__ == "__main__":
    unittest.main()
