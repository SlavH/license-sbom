import json
import uuid
from datetime import datetime, timezone

from src.scanner import Dependency


def generate_spdx_id() -> str:
    return f"SPDXRef-{uuid.uuid4().hex[:12]}"


def build_spdx_json(deps: list[Dependency], document_name: str = "sbom-document") -> dict:
    """Build an SPDX 2.3 JSON SBOM document."""
    doc_id = f"SPDXRef-DOCUMENT-{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    packages = []
    relationships = []

    for dep in deps:
        pkg_id = generate_spdx_id()
        license_concluded = dep.license_id or "LicenseRef-unknown"
        packages.append({
            "SPDXID": pkg_id,
            "name": dep.name,
            "versionInfo": dep.version if dep.version != "latest" else "unknown",
            "supplier": "NOASSERTION",
            "downloadLocation": "NOASSERTION",
            "filesAnalyzed": False,
            "licenseConcluded": license_concluded,
            "licenseDeclared": license_concluded,
            "copyrightText": "NOASSERTION",
            "externalRefs": [
                {
                    "referenceCategory": "PACKAGE-MANAGER",
                    "referenceType": _ref_type(dep.ecosystem),
                    "referenceLocator": f"pkg:{dep.ecosystem}/{dep.name}@{dep.version}" if dep.version != "latest" else f"pkg:{dep.ecosystem}/{dep.name}",
                }
            ],
        })
        relationships.append({
            "spdxElementId": doc_id,
            "relatedSpdxElement": pkg_id,
            "relationshipType": "CONTAINS",
        })

    return {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": doc_id,
        "name": document_name,
        "documentNamespace": f"https://github.com/SlavH/license-sbom/{doc_id}",
        "creationInfo": {
            "created": now,
            "creators": ["Tool: license-sbom-1.0.0"],
            "licenseListVersion": "3.21",
        },
        "packages": packages,
        "relationships": relationships,
    }


def build_spdx_tag_value(deps: list[Dependency], document_name: str = "sbom-document") -> str:
    """Build an SPDX 2.3 Tag-Value SBOM document."""
    doc_id = f"SPDXRef-DOCUMENT-{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines = [
        f"SPDXVersion: SPDX-2.3",
        f"DataLicense: CC0-1.0",
        f"SPDXID: {doc_id}",
        f"DocumentName: {document_name}",
        f"DocumentNamespace: https://github.com/SlavH/license-sbom/{doc_id}",
        f"Creator: Tool: license-sbom-1.0.0",
        f"Created: {now}",
        "",
    ]

    for dep in deps:
        pkg_id = generate_spdx_id()
        license_concluded = dep.license_id or "LicenseRef-unknown"
        version = dep.version if dep.version != "latest" else "NOASSERTION"
        lines.extend([
            f"PackageName: {dep.name}",
            f"SPDXID: {pkg_id}",
            f"PackageVersion: {version}",
            f"PackageSupplier: NOASSERTION",
            f"PackageDownloadLocation: NOASSERTION",
            f"FilesAnalyzed: false",
            f"LicenseConcluded: {license_concluded}",
            f"LicenseDeclared: {license_concluded}",
            f"PackageCopyrightText: NOASSERTION",
            "",
            f"ExternalRef: PACKAGE-MANAGER {_ref_type(dep.ecosystem)} pkg:{dep.ecosystem}/{dep.name}@{dep.version}" if dep.version != "latest" else f"ExternalRef: PACKAGE-MANAGER {_ref_type(dep.ecosystem)} pkg:{dep.ecosystem}/{dep.name}",
            f"Relationship: {doc_id} CONTAINS {pkg_id}",
            "",
        ])

    return "\n".join(lines)


def _ref_type(ecosystem: str) -> str:
    """Map ecosystem to SPDX external reference type."""
    return {
        "pypi": "pypi",
        "npm": "npm",
        "crates": "cargo",
    }.get(ecosystem, "generic")
