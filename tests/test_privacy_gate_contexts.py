#!/usr/bin/env python3
"""Verify contextual privacy findings through the shared scanner and local review."""

import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("privacy_gate", ROOT / "scripts/privacy_gate.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class PrivacyContextTests(unittest.TestCase):
    def test_transport_and_code_syntax_are_not_contact_addresses(self):
        content = (
            b'git remote add origin git@github.com:owner/project.git\n'
            b'origin is `git@github.com:owner/project.git`\n'
            b'"ssh://git@github.com/owner/project.git"\n'
            b'"https://${remote#git@github.com:}"\n'
            b'CLAUDE.md is an `@AGENTS.md` pointer\n'
            b'raise "unexpected token: #{@tokens.first.inspect}"\n'
            b'git config user.email fixture@primary.test\n'
            b'https://pool-user:pool-password@example.invalid/repo.git\n'
            b'https://user:secret@plain.example.test/\n'
            b'https://user@github.com/owner/project\n'
            b'https://user:pass@github.com/owner/project\n'
        )
        self.assertEqual(gate.scanner.scan_content(content, 'blob'), set())
        self.assertEqual(gate.redact(content, ()), (content, set()))
        address = b'build-bot' + b'@company.internal'
        mixed = content + b'email=' + address + b'\n'
        hits = gate.value_records(mixed, 'example.txt', {'email'}, (), 'index')
        self.assertEqual([hit['value'] for hit in hits], [address.decode()])
        self.assertEqual(gate.scanner.scan_content(mixed, 'blob'), {'email'})

    def test_license_copyright_notice_is_public_attribution(self):
        notice = b'bc7decomp.c/.h: Copyright (c) 2015 Harm Hanemaaijer <vendor-license' + b'@public-upstream.org>\n'
        self.assertEqual(gate.scanner.scan_content(notice, 'blob'), set())
        self.assertEqual(gate.redact(notice, ()), (notice, set()))
        # A contact address near the same words is not attribution: the address
        # must sit in angle brackets on the copyright line.
        contact = b'Copyright (c) 2026 Example\nsupport: operator' + b'@company.internal\n'
        self.assertEqual(gate.scanner.scan_content(contact, 'blob'), {'email'})
        self.assertEqual(gate.scanner.scan_content(
            b'Copyright (c) 2026 owner ' + b'owner' + b'@company.internal\n', 'blob'), {'email'})

    def test_versions_and_network_addresses_are_distinguished(self):
        content = (
            b'Linux version 6.18.54.1-microsoft-standard-WSL2\n'
            b'for version in 0.163.0 ' + b'\\\n'
            b'    0.166.0.1 1.2.0.1; do\n'
            b'0.10.0 0.10.0.1 newer\n'
        )
        self.assertEqual(gate.scanner.scan_content(content, 'blob'), set())
        self.assertEqual(gate.redact(content, ()), (content, set()))
        address = b'10.14' + b'.12.34'
        mixed = content + b'host=' + address + b'\n'
        hits = gate.value_records(mixed, 'example.txt', {'ip_address'}, (), 'index')
        self.assertEqual([hit['value'] for hit in hits], [address.decode()])
        self.assertEqual(gate.scanner.scan_content(mixed, 'blob'), {'ip_address'})

    def test_neighboring_private_values_still_flag(self):
        address = b'10.14' + b'.12.34'
        personal = b'employee' + b'@company.internal'
        examples = (
            (b'Linux version 6.18.54.1-WSL2 host=' + address, 'ip_address', address),
            (b'for version in 0.166.0.1; do\n host=' + address + b'\ndone\n', 'ip_address', address),
            (b'compare 0.10.0 and endpoint ' + address, 'ip_address', address),
            (b'git remote add origin git' + b'@company.internal:org/repo.git', 'email', b'git' + b'@company.internal'),
            (b'https://user:confidential-value' + b'@github.com/repo.git', 'email', b'confidential-value' + b'@github.com'),
            (b'```\n' + personal + b'\n```', 'email', personal),
            (b'for version in "$(echo ' + address + b')"; do :; done', 'ip_address', address),
            (b'Linux version ' + address + b'-series host=' + address, 'ip_address', address),
            (b'employee' + b'@tokens.first #{@tokens.first.inspect}', 'email', b'employee' + b'@tokens.first'),
            (b'employee!' + b'@company.md', 'email', b'employee!' + b'@company.md'),
            (b'https://user:confidential-value' + b'@staging.test/repo.git', 'email', b'confidential-value' + b'@staging.test'),
            (b'ssh://git@github.com/owner/' + personal, 'email', b'owner/' + personal),
        )
        for content, category, value in examples:
            with self.subTest(category=category):
                findings = gate.scanner.scan_content(content, 'blob')
                self.assertIn(category, findings)
                rows = gate.value_records(content, 'example.txt', findings, (), 'index')
                self.assertIn(value.decode(), [row['value'] for row in rows])

    def test_dotted_call_prefix_is_source_not_a_credential(self):
        code = b'password = authority.group("password")\n'
        self.assertEqual(gate.scanner.scan_content(code, 'blob'), set())
        literal = b'password = "hunter2secret"\n'
        self.assertEqual(gate.scanner.scan_content(literal, 'blob'), {'credential'})

    def test_unquoted_expression_is_not_a_credential_literal(self):
        code = b'password = next((line for line in output), None)\n'
        self.assertEqual(gate.scanner.scan_content(code, 'blob'), set())
        self.assertEqual(gate.redact(code, ()), (code, set()))
        literal = b'password = "next((line-like-value)"\n'
        self.assertEqual(gate.scanner.scan_content(literal, 'blob'), {'credential'})
        token = b'ghp_' + b'aB7C9dE2' * 5
        self.assertIn('provider_token', gate.scanner.scan_content(code + token, 'blob'))

    def test_binary_media_bytes_are_not_contact_or_address_findings(self):
        media = b'GIF89a\x00' + b'build-bot' + b'@company.internal' + b'\x00' + b'10.14' + b'.12.34'
        self.assertEqual(gate.scanner.scan_content(media, 'blob'), {'email', 'ip_address'})
        self.assertEqual(gate.blob_categories(media), set())
        # The same bytes in a text blob still flag, so real leaks stay caught.
        text = b'build-bot' + b'@company.internal\nhost=10.14' + b'.12.34\n'
        self.assertEqual(gate.blob_categories(text), {'email', 'ip_address'})


if __name__ == '__main__':
    unittest.main()
