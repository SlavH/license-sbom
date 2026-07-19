import json

from src.scanner import Dependency
from src.spdx import build_spdx_json, build_spdx_tag_value


def test_build_spdx_json_structure():
    deps = [
        Dependency(name="requests", version="2.28.0", ecosystem="pypi", license_id="Apache-2.0"),
        Dependency(name="react", version="18.2.0", ecosystem="npm", license_id="MIT"),
    ]
    doc = build_spdx_json(deps, document_name="test-sbom")

    assert doc["spdxVersion"] == "SPDX-2.3"
    assert doc["dataLicense"] == "CC0-1.0"
    assert doc["name"] == "test-sbom"
    assert len(doc["packages"]) == 2
    assert len(doc["relationships"]) == 2

    pkg_names = {p["name"] for p in doc["packages"]}
    assert "requests" in pkg_names
    assert "react" in pkg_names


def test_build_spdx_json_unknown_license():
    deps = [Dependency(name="mystery-pkg", version="1.0", ecosystem="pypi", license_id=None)]
    doc = build_spdx_json(deps)
    pkg = doc["packages"][0]
    assert pkg["licenseConcluded"] == "LicenseRef-unknown"


def test_build_spdx_tag_value():
    deps = [Dependency(name="flask", version="2.3.1", ecosystem="pypi", license_id="BSD-3-Clause")]
    tv = build_spdx_tag_value(deps, document_name="test")

    assert "SPDXVersion: SPDX-2.3" in tv
    assert "PackageName: flask" in tv
    assert "LicenseConcluded: BSD-3-Clause" in tv
    assert "PackageVersion: 2.3.1" in tv


def test_build_spdx_tag_value_unknown():
    deps = [Dependency(name="unknown-pkg", version="0.1", ecosystem="pypi", license_id=None)]
    tv = build_spdx_tag_value(deps)
    assert "LicenseConcluded: LicenseRef-unknown" in tv


def test_spdx_json_is_valid_json():
    deps = [Dependency(name="test", version="1.0", ecosystem="pypi", license_id="MIT")]
    doc = build_spdx_json(deps)
    serialized = json.dumps(doc)
    parsed = json.loads(serialized)
    assert parsed["spdxVersion"] == "SPDX-2.3"
