import json
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Dependency:
    name: str
    version: str
    ecosystem: str
    license_id: str | None = None


def scan_requirements_txt(file_path: Path) -> list[Dependency]:
    """Parse requirements.txt for Python dependencies."""
    deps = []
    try:
        content = file_path.read_text(encoding="utf-8")
    except OSError:
        return deps

    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue

        # Strip extras first: package[extra] -> package
        clean = re.sub(r'\[.*?\]', '', line)
        match = re.match(r'^([a-zA-Z0-9_.-]+)\s*([><=~!]+.+)?$', clean)
        if match:
            name = match.group(1).strip()
            version = (match.group(2) or "latest").strip()
            deps.append(Dependency(name=name, version=version, ecosystem="pypi"))

    return deps


def scan_pyproject_toml(file_path: Path) -> list[Dependency]:
    """Parse pyproject.toml for Python dependencies."""
    deps = []
    try:
        content = file_path.read_text(encoding="utf-8")
    except OSError:
        return deps

    in_deps = False
    for line in content.splitlines():
        stripped = line.strip()

        # Detect dependencies = [ on its own line (multi-line array)
        if re.match(r'^dependencies\s*=\s*\[', stripped):
            in_deps = True
            # Check for single-line: dependencies = ["pkg1", "pkg2"]
            if ']' in stripped:
                # Parse all quoted entries on this line
                for q_match in re.finditer(r'"([^"]+)"', stripped):
                    entry = q_match.group(1)
                    pkg_match = re.match(r'^([a-zA-Z0-9_.-]+)\s*([><=~!]+.+)?$', entry)
                    if pkg_match:
                        name = pkg_match.group(1)
                        version = (pkg_match.group(2) or "latest").strip()
                        deps.append(Dependency(name=name, version=version, ecosystem="pypi"))
                in_deps = False
            continue

        if stripped.startswith("[") and in_deps:
            in_deps = False
            continue

        if in_deps:
            match = re.match(r'["\']([a-zA-Z0-9_.-]+)\s*([><=~!]+.+)?["\']', stripped)
            if match:
                name = match.group(1)
                version = (match.group(2) or "latest").strip()
                deps.append(Dependency(name=name, version=version, ecosystem="pypi"))

    return deps


def scan_package_json(file_path: Path) -> list[Dependency]:
    """Parse package.json for npm dependencies."""
    deps = []
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return deps

    for section in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        for name, version in data.get(section, {}).items():
            version_clean = version.lstrip("^~>=<!")
            deps.append(Dependency(name=name, version=version_clean, ecosystem="npm"))

    return deps


def scan_cargo_toml(file_path: Path) -> list[Dependency]:
    """Parse Cargo.toml for Rust dependencies."""
    deps = []
    try:
        content = file_path.read_text(encoding="utf-8")
    except OSError:
        return deps

    in_deps = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped in ("[dependencies]", "[dev-dependencies]", "[build-dependencies]"):
            in_deps = True
            continue
        if stripped.startswith("[") and in_deps:
            in_deps = False
            continue

        if in_deps:
            match = re.match(r'^([a-zA-Z0-9_-]+)\s*=\s*"([^"]+)"', stripped)
            if match:
                deps.append(Dependency(name=match.group(1), version=match.group(2), ecosystem="crates"))
                continue
            match = re.match(r'^([a-zA-Z0-9_-]+)\s*=\s*\{.*?version\s*=\s*"([^"]+)"', stripped)
            if match:
                deps.append(Dependency(name=match.group(1), version=match.group(2), ecosystem="crates"))

    return deps


def scan_project(directory: str) -> list[Dependency]:
    """Scan a directory for all supported dependency files."""
    root = Path(directory)
    all_deps = []

    for req_file in root.rglob("requirements*.txt"):
        all_deps.extend(scan_requirements_txt(req_file))
    for pyproject in root.rglob("pyproject.toml"):
        all_deps.extend(scan_pyproject_toml(pyproject))
    for pkg_file in root.rglob("package.json"):
        if "node_modules" not in str(pkg_file):
            all_deps.extend(scan_package_json(pkg_file))
    for cargo_file in root.rglob("Cargo.toml"):
        if "target" not in str(cargo_file):
            all_deps.extend(scan_cargo_toml(cargo_file))

    return all_deps
