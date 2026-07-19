import argparse
import json
import sys
from pathlib import Path

from src.scanner import scan_project, Dependency
from src.licenses import lookup_license
from src.spdx import build_spdx_json, build_spdx_tag_value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="license-sbom",
        description="Cross-language dependency license checker with SPDX SBOM output",
    )
    parser.add_argument("--version", action="version", version="license-sbom 1.0.0")

    sub = parser.add_subparsers(dest="command")

    check = sub.add_parser("check", help="Check licenses of project dependencies")
    check.add_argument("--dir", default=".", help="Project directory (default: .)")
    check.add_argument("--unknown-only", action="store_true", help="Only show unknown licenses")
    check.add_argument("--json", action="store_true", dest="output_json", help="Output as JSON")

    sbom = sub.add_parser("sbom", help="Generate SPDX SBOM document")
    sbom.add_argument("--dir", default=".", help="Project directory (default: .)")
    sbom.add_argument("--format", choices=["json", "tag-value"], default="json", help="Output format (default: json)")
    sbom.add_argument("--output", "-o", help="Output file (default: stdout)")

    ci = sub.add_parser("ci", help="CI mode - fail on issues")
    ci.add_argument("--dir", default=".", help="Project directory (default: .)")
    ci.add_argument("--fail-on", choices=["unknown", "copyleft", "any"], default="unknown",
                     help="Exit 1 if issues at this level are found (default: unknown)")

    return parser


def resolve_licenses(deps: list[Dependency]) -> list[Dependency]:
    """Look up license info for all dependencies."""
    for dep in deps:
        dep.license_id = lookup_license(dep.name, dep.ecosystem)

    # Check for local override file
    override_path = Path("sbom-licenses.json")
    if override_path.exists():
        try:
            overrides = json.loads(override_path.read_text(encoding="utf-8"))
            for dep in deps:
                if dep.name in overrides:
                    dep.license_id = overrides[dep.name]
        except (json.JSONDecodeError, OSError):
            pass

    return deps


def format_check_report(deps: list[Dependency], unknown_only: bool) -> str:
    """Format a human-readable license check report."""
    if unknown_only:
        deps = [d for d in deps if not d.license_id]

    if not deps:
        return "All dependencies have known licenses." if not unknown_only else "No unknown licenses found."

    lines = []
    lines.append(f"License Check Report")
    lines.append(f"{'=' * 60}")

    # Group by ecosystem
    by_eco: dict[str, list[Dependency]] = {}
    for dep in deps:
        by_eco.setdefault(dep.ecosystem, []).append(dep)

    for eco, eco_deps in sorted(by_eco.items()):
        lines.append(f"\n  [{eco.upper()}]")
        for dep in eco_deps:
            status = dep.license_id if dep.license_id else "UNKNOWN"
            icon = "OK" if dep.license_id else "??"
            lines.append(f"    [{icon}] {dep.name:30s} {dep.version:20s} {status}")

    total = len(deps)
    known = sum(1 for d in deps if d.license_id)
    unknown = total - known
    lines.append(f"\n{'=' * 60}")
    lines.append(f"Total: {total}  Known: {known}  Unknown: {unknown}")
    return "\n".join(lines)


def cmd_check(args):
    deps = scan_project(args.dir)
    deps = resolve_licenses(deps)

    if args.output_json:
        out = [
            {"name": d.name, "version": d.version, "ecosystem": d.ecosystem, "license": d.license_id}
            for d in deps
        ]
        print(json.dumps(out, indent=2))
    else:
        print(format_check_report(deps, args.unknown_only))


def cmd_sbom(args):
    deps = scan_project(args.dir)
    deps = resolve_licenses(deps)

    if args.format == "json":
        doc = build_spdx_json(deps)
        output = json.dumps(doc, indent=2)
    else:
        output = build_spdx_tag_value(deps)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"SBOM written to {args.output}", file=sys.stderr)
    else:
        print(output)


def cmd_ci(args):
    deps = scan_project(args.dir)
    deps = resolve_licenses(deps)

    fail_on = args.fail_on
    issues = []

    if fail_on in ("unknown", "any"):
        unknown = [d for d in deps if not d.license_id]
        for d in unknown:
            issues.append(f"Unknown license: {d.name} ({d.ecosystem})")

    if issues:
        print("CI check FAILED:", file=sys.stderr)
        for issue in issues:
            print(f"  - {issue}", file=sys.stderr)
        sys.exit(1)
    else:
        print("CI check passed - no license issues found.")


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "check":
        cmd_check(args)
    elif args.command == "sbom":
        cmd_sbom(args)
    elif args.command == "ci":
        cmd_ci(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
