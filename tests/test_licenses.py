from src.licenses import lookup_license, get_all_licenses, PYPI_LICENSES, NPM_LICENSES, CRATES_LICENSES


def test_lookup_pypi_license():
    assert lookup_license("requests", "pypi") == "Apache-2.0"
    assert lookup_license("flask", "pypi") == "BSD-3-Clause"
    assert lookup_license("fastapi", "pypi") == "MIT"


def test_lookup_npm_license():
    assert lookup_license("react", "npm") == "MIT"
    assert lookup_license("typescript", "npm") == "Apache-2.0"
    assert lookup_license("lodash", "npm") == "MIT"


def test_lookup_crate_license():
    assert lookup_license("serde", "crates") == "MIT OR Apache-2.0"
    assert lookup_license("tokio", "crates") == "MIT"


def test_lookup_unknown():
    assert lookup_license("nonexistent-package-xyz", "pypi") is None
    assert lookup_license("nonexistent-pkg", "npm") is None


def test_get_all_licenses():
    all_licenses = get_all_licenses()
    assert "pypi" in all_licenses
    assert "npm" in all_licenses
    assert "crates" in all_licenses
    assert len(all_licenses["pypi"]) > 50
    assert len(all_licenses["npm"]) > 50
    assert len(all_licenses["crates"]) > 50
