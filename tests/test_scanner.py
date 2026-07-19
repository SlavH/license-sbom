import json
import os
import tempfile
from pathlib import Path

from src.scanner import scan_requirements_txt, scan_package_json, scan_cargo_toml, scan_pyproject_toml, scan_project


def test_scan_requirements_txt():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("requests>=2.28.0\nflask==2.3.1\n# comment\nnumpy\npandas[extra]>=1.5.0\n")
        f.flush()
        path = f.name

    try:
        deps = scan_requirements_txt(Path(path))
        names = [d.name for d in deps]
        assert "requests" in names
        assert "flask" in names
        assert "numpy" in names
        assert "pandas" in names
        assert len(deps) == 4
        assert deps[0].ecosystem == "pypi"
    finally:
        os.unlink(path)


def test_scan_package_json():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump({
            "name": "test-app",
            "dependencies": {"react": "^18.2.0", "axios": "^1.4.0"},
            "devDependencies": {"jest": "^29.5.0"},
        }, f)
        f.flush()
        path = f.name

    try:
        deps = scan_package_json(Path(path))
        names = {d.name for d in deps}
        assert "react" in names
        assert "axios" in names
        assert "jest" in names
        assert all(d.ecosystem == "npm" for d in deps)
    finally:
        os.unlink(path)


def test_scan_cargo_toml():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
        f.write('[dependencies]\nserde = "1.0"\ntokio = { version = "1.28", features = ["full"] }\n\n[dev-dependencies]\nassert_cmd = "2.0"\n')
        f.flush()
        path = f.name

    try:
        deps = scan_cargo_toml(Path(path))
        names = {d.name for d in deps}
        assert "serde" in names
        assert "tokio" in names
        assert "assert_cmd" in names
        assert all(d.ecosystem == "crates" for d in deps)
    finally:
        os.unlink(path)


def test_scan_pyproject_toml():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
        f.write('[project]\nname = "test"\ndependencies = ["fastapi>=0.100.0", "uvicorn>=0.22.0"]\n')
        f.flush()
        path = f.name

    try:
        deps = scan_pyproject_toml(Path(path))
        names = [d.name for d in deps]
        assert "fastapi" in names
        assert "uvicorn" in names
    finally:
        os.unlink(path)


def test_scan_project_finds_multiple_ecosystems():
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create requirements.txt
        req = Path(tmpdir) / "requirements.txt"
        req.write_text("requests>=2.28\nflask>=2.0\n")

        # Create package.json
        pkg = Path(tmpdir) / "package.json"
        pkg.write_text(json.dumps({"dependencies": {"react": "^18.0.0"}}))

        # Create Cargo.toml
        cargo = Path(tmpdir) / "Cargo.toml"
        cargo.write_text('[dependencies]\nserde = "1.0"\n')

        deps = scan_project(tmpdir)
        ecosystems = {d.ecosystem for d in deps}
        assert "pypi" in ecosystems
        assert "npm" in ecosystems
        assert "crates" in ecosystems
