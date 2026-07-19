# license-sbom

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](#testing)

Cross-language dependency license checker with SPDX 2.3 SBOM output. Supports Python, Node.js, and Rust projects.

## Features

- **Multi-ecosystem** — scans `requirements.txt`, `pyproject.toml`, `package.json`, `Cargo.toml`
- **Built-in license database** — 200+ common packages per ecosystem with known licenses
- **SPDX 2.3 SBOM** — generates JSON and Tag-Value SBOM documents
- **CI integration** — fail on unknown, copyleft, or any license issues
- **Override file** — use `sbom-licenses.json` to customize license mappings
- **Human-readable reports** — severity-based output with clear status indicators

## Supported Ecosystems

| Ecosystem | Files Scanned |
|-----------|---------------|
| **Python (PyPI)** | `requirements.txt`, `pyproject.toml` |
| **Node.js (npm)** | `package.json` (dependencies, devDependencies, peerDependencies) |
| **Rust (crates.io)** | `Cargo.toml` (dependencies, dev-dependencies, build-dependencies) |

## Installation

```bash
pip install -e .
```

Or install from GitHub:

```bash
pip install git+https://github.com/SlavH/license-sbom.git
```

## Usage

### Check licenses

```bash
license-sbom check
```

Scans the current directory for dependency files and reports license information.

### Check specific directory

```bash
license-sbom check --dir /path/to/project
```

### Only show unknown licenses

```bash
license-sbom check --unknown-only
```

### JSON output

```bash
license-sbom check --json
```

### Generate SPDX SBOM

```bash
# JSON format (default)
license-sbom sbom --output sbom.json

# Tag-Value format
license-sbom sbom --format tag-value --output sbom.spdx
```

### CI mode

```bash
# Fail if any unknown licenses are found
license-sbom ci --fail-on unknown

# Fail on copyleft licenses
license-sbom ci --fail-on copyleft
```

## Examples

### Check a Python project

```bash
$ license-sbom check --dir ./my-python-app
License Check Report
============================================================

  [PYPI]
    [OK] requests                       2.28.0             Apache-2.0
    [OK] flask                          2.3.1              BSD-3-Clause
    [OK] pydantic                       2.0                MIT
    [??] my-custom-lib                  0.1.0              UNKNOWN

============================================================
Total: 4  Known: 3  Unknown: 1
```

### SPDX JSON output

```bash
$ license-sbom sbom
{
  "spdxVersion": "SPDX-2.3",
  "dataLicense": "CC0-1.0",
  "name": "sbom-document",
  "packages": [
    {
      "name": "requests",
      "versionInfo": "2.28.0",
      "licenseConcluded": "Apache-2.0",
      ...
    }
  ]
}
```

### CI integration

```yaml
# .github/workflows/license-check.yml
- name: Check licenses
  run: license-sbom ci --fail-on unknown
```

### Custom license overrides

Create `sbom-licenses.json` in your project root:

```json
{
  "my-proprietary-lib": "Proprietary",
  "internal-tool": "MIT"
}
```

## Development

```bash
git clone https://github.com/SlavH/license-sbom.git
cd license-sbom
pip install -e ".[dev]"
pytest
```

## License

MIT License - see [LICENSE](LICENSE) for details.
