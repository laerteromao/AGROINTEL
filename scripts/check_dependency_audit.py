"""Valida a exceção temporária do CVE do Pillow no relatório pip-audit.

A exceção só é aceita enquanto o ambiente resolve exatamente Pillow 13.0.0,
o único achado é CVE-2026-137940 e o advisory ainda não lista versão corrigida.
Assim que qualquer condição mudar, o CI falha e exige remover a exceção.
"""
import json
import sys
from pathlib import Path

CVE = "CVE-2026-137940"
EXPECTED_PACKAGE = "pillow"
EXPECTED_VERSION = "13.0.0"


def validate(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("dependencies"), list):
        raise ValueError("Formato JSON inesperado do pip-audit.")
    found = []
    for package in payload["dependencies"]:
        if not isinstance(package, dict):
            raise ValueError("Entrada de pacote inválida no relatório.")
        for vuln in package.get("vulns", []):
            found.append((package, vuln))
    if len(found) != 1:
        raise ValueError(
            "A exceção temporária exige exatamente um achado; "
            "remova-a ou trate os novos achados."
        )
    package, vuln = found[0]
    aliases = set(vuln.get("aliases") or [])
    identifiers = {vuln.get("id")} | aliases
    if CVE not in identifiers:
        raise ValueError("O achado mudou; reavalie e remova a exceção antiga.")
    if package.get("name", "").lower() != EXPECTED_PACKAGE:
        raise ValueError("O pacote afetado mudou; a exceção não se aplica.")
    if package.get("version") != EXPECTED_VERSION:
        raise ValueError("A versão do Pillow mudou; remova a exceção e audite novamente.")
    if vuln.get("fix_versions"):
        raise ValueError("Já existe versão corrigida; remova imediatamente a exceção.")
    return True


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "pip-audit.json")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        validate(payload)
    except Exception as exc:
        print(f"DEPENDENCY AUDIT GUARD FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "DEPENDENCY AUDIT GUARD OK: única exceção temporária é "
        "CVE-2026-137940 em Pillow 13.0.0, sem versão corrigida listada."
    )


if __name__ == "__main__":
    main()
