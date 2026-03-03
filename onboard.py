"""
Developer Onboarding Check Script.

Run this script on your first day to verify your development
environment is configured correctly.
"""

import importlib
import importlib.metadata
import os
import subprocess
import sys
from datetime import datetime

REPORT_FILE = "setup_report.txt"
MIN_PYTHON_MAJOR = 3
MIN_PYTHON_MINOR = 10
CONNECTIVITY_URL = "https://www.google.com"
CONNECTIVITY_TIMEOUT = 5


# ---------------------------------------------------------------------------
# Individual check helpers
# ---------------------------------------------------------------------------


def check_python_version():
    """Return (passed, label, detail) for Python version check."""
    major, minor, micro = sys.version_info[:3]
    version_str = f"{major}.{minor}.{micro}"
    passed = (major, minor) >= (MIN_PYTHON_MAJOR, MIN_PYTHON_MINOR)
    if passed:
        detail = (
            f"Python version: {version_str}"
            f" (>= {MIN_PYTHON_MAJOR}.{MIN_PYTHON_MINOR} required)"
        )
    else:
        detail = (
            f"Python version: {version_str} "
            f"(WARNING: requires >= {MIN_PYTHON_MAJOR}.{MIN_PYTHON_MINOR})"
        )
    return passed, "Python version", detail


def check_virtual_environment():
    """Return (passed, label, detail) for virtual-environment check."""
    in_venv = sys.prefix != sys.base_prefix
    if in_venv:
        venv_name = os.path.basename(sys.prefix)
        detail = f"Virtual environment: Active ({venv_name})"
    else:
        detail = "Virtual environment: ERROR - not running inside a venv"
    return in_venv, "Virtual environment", detail


def _get_package_version(package_name):
    """Return the installed version string for *package_name*, or None."""
    try:
        return importlib.metadata.version(package_name)
    except importlib.metadata.PackageNotFoundError:
        return None


def check_package_importable(package_name, import_name=None):
    """
    Try to import *import_name* (defaults to *package_name*) and retrieve
    the installed version.  Returns (passed, label, detail).
    """
    import_name = import_name or package_name
    version = _get_package_version(package_name)
    try:
        importlib.import_module(import_name)
        if version:
            detail = f"{package_name} installed: version {version}"
        else:
            detail = f"{package_name} installed: version unknown"
        return True, f"{package_name} installed", detail
    except ImportError:
        detail = f"{package_name} installed: ERROR – could not import '{import_name}'"
        return False, f"{package_name} installed", detail


def check_internet_connectivity():
    """Return (passed, label, detail) for internet-connectivity check."""
    try:
        import requests  # pylint: disable=import-outside-toplevel

        response = requests.get(CONNECTIVITY_URL, timeout=CONNECTIVITY_TIMEOUT)
        if response.status_code < 400:
            detail = "Internet connectivity: OK"
            return True, "Internet connectivity", detail
        detail = f"Internet connectivity: HTTP {response.status_code}"
        return False, "Internet connectivity", detail
    except ImportError:
        detail = "Internet connectivity: ERROR – requests not installed"
        return False, "Internet connectivity", detail
    except Exception as exc:  # pylint: disable=broad-except
        detail = f"Internet connectivity: FAILED – {exc}"
        return False, "Internet connectivity", detail


def list_installed_packages():
    """Return a formatted string listing all installed packages."""
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=columns"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------


def run_all_checks():
    """Execute every check and return a list of (passed, label, detail)."""
    checks = []
    checks.append(check_python_version())
    checks.append(check_virtual_environment())
    checks.append(check_package_importable("pylint"))
    checks.append(check_package_importable("black"))
    checks.append(check_internet_connectivity())
    checks.append(check_package_importable("numpy"))
    return checks


def build_report(checks, packages_list):
    """Build and return the full report as a string."""
    lines = []
    lines.append("=== Developer Onboarding Check ===")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    for passed, _label, detail in checks:
        prefix = "[PASS]" if passed else "[FAIL]"
        lines.append(f"{prefix} {detail}")

    passed_count = sum(1 for p, _, _ in checks if p)
    total = len(checks)
    tick = "✓" if passed_count == total else "✗"

    lines.append("---")
    lines.append(f"Result: {passed_count}/{total} checks passed {tick}")
    lines.append(f"Report saved to: {REPORT_FILE}")

    lines.append("")
    lines.append("=== Installed Packages ===")
    lines.append(packages_list)

    return "\n".join(lines)


def save_report(report_text):
    """Write *report_text* to REPORT_FILE."""
    with open(REPORT_FILE, "w", encoding="utf-8") as fh:
        fh.write(report_text)
        fh.write("\n")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Run all onboarding checks, print results, and save the report."""
    checks = run_all_checks()
    packages_list = list_installed_packages()
    report = build_report(checks, packages_list)

    print(report)
    save_report(report)


if __name__ == "__main__":
    main()
