"""Testes da guarda para exceção temporária de dependência vulnerável."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_dependency_audit import validate, CVE


def report(version="13.0.0", fix_versions=None, extra=False):
    vulns = [{
        "id": "GHSA-rr9w-vmjp-9cg9",
        "aliases": [CVE],
        "fix_versions": fix_versions or [],
    }]
    if extra:
        vulns.append({"id": "OTHER-CVE", "aliases": [], "fix_versions": []})
    return {"dependencies": [{"name": "Pillow", "version": version, "vulns": vulns}], "fixes": []}


class DependencyAuditGuardTests(unittest.TestCase):
    def test_accepts_only_the_documented_unfixed_pillow_advisory(self):
        self.assertTrue(validate(report()))

    def test_rejects_new_pillow_version(self):
        with self.assertRaises(ValueError):
            validate(report(version="13.1.0"))

    def test_rejects_when_fix_version_is_available(self):
        with self.assertRaises(ValueError):
            validate(report(fix_versions=["13.1.0"]))

    def test_rejects_any_additional_vulnerability(self):
        with self.assertRaises(ValueError):
            validate(report(extra=True))

    def test_rejects_empty_report_so_exception_cannot_become_permanent(self):
        with self.assertRaises(ValueError):
            validate({"dependencies": [], "fixes": []})


if __name__ == "__main__":
    unittest.main()
