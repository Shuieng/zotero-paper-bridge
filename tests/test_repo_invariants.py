"""Executable repository invariants replacing prose rules in CONTRIBUTING/SECURITY/docs."""

from __future__ import annotations

import ast
import importlib
import json
import plistlib
import re
import sys
from pathlib import Path

import pytest

from paper_bridge.client import cli as helper_cli
from paper_bridge.common.models import IngestRequest
from paper_bridge.common.security import ALLOWED_ACADEMIC_SUFFIXES
from paper_bridge.server import cli as server_cli
from paper_bridge.server.queue_store import QueueEntry

ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = ROOT / "paper_bridge"
OPTIONAL_DEPENDENCY_FILES = {Path("paper_bridge/server/mcp_bridge.py")}

BANNED_COMPLIANCE_TERMS = (
    "cloudscraper",
    "curl_cffi",
    "undetected_chromedriver",
    "playwright_stealth",
    "2captcha",
    "anticaptcha",
    "capsolver",
    "sci-hub",
    "scihub",
    "libgen",
    "annas-archive",
    "z-lib",
)

DISALLOWED_TLS_PATTERNS = (
    "CERT_NONE",
    "_create_unverified_context",
    "check_hostname = False",
    "verify=False",
)

PERSONAL_PATH_RE = re.compile(
    r"(?:/home/[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+)"
)
PRIVATE_KEY_RE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HTML_REF_RE = re.compile(r'(?:href|src)=["\']([^"\']+)["\']')


def _load_pyproject() -> dict:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    if sys.version_info >= (3, 11):
        import tomllib

        return tomllib.loads(text)
    # Minimal Python 3.10 fallback for [project] and [project.scripts]
    section = ""
    project: dict = {}
    scripts: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            continue
        if "=" in line:
            key, val = [part.strip() for part in line.split("=", 1)]
            if section == "project":
                if key == "dependencies" and val == "[]":
                    project["dependencies"] = []
                elif key == "readme" and val.startswith('"') and val.endswith('"'):
                    project["readme"] = val[1:-1]
            elif section == "project.scripts" and val.startswith('"') and val.endswith('"'):
                scripts[key] = val[1:-1]
    project["scripts"] = scripts
    return {"project": project}


def test_core_package_uses_stdlib_only() -> None:
    """Enforce zero third-party runtime dependencies in core modules (excluding mcp_bridge.py)."""
    allowed = set(sys.stdlib_module_names) | {"paper_bridge", "__future__", "tomllib"}
    violations: list[str] = []

    for py_file in sorted(PACKAGE_DIR.rglob("*.py")):
        rel = py_file.relative_to(ROOT)
        if rel in OPTIONAL_DEPENDENCY_FILES:
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(rel))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".", 1)[0]
                    if top not in allowed:
                        violations.append(f"{rel}:{node.lineno} imports third-party module {alias.name!r}")
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                top = node.module.split(".", 1)[0]
                if top not in allowed:
                    violations.append(f"{rel}:{node.lineno} imports third-party module {node.module!r}")

    assert violations == []


def test_pyproject_zero_core_deps_and_valid_entrypoints() -> None:
    data = _load_pyproject()
    project = data["project"]
    assert project.get("dependencies") == []

    readme = project.get("readme")
    if isinstance(readme, str):
        assert (ROOT / readme).is_file(), f"Missing readme referenced by pyproject.toml: {readme}"

    for name, target in (project.get("scripts") or {}).items():
        mod_name, func_name = target.split(":", 1)
        mod = importlib.import_module(mod_name)
        fn = getattr(mod, func_name, None)
        assert callable(fn), f"Console script {name!r} target {target!r} is not callable"


def test_publisher_compliance_and_tls_invariants() -> None:
    """Enforce no anti-bot evasion, shadow libraries, or disabled TLS verification in package code."""
    files = list(sorted(PACKAGE_DIR.rglob("*.py"))) + [ROOT / "pyproject.toml"]
    violations: list[str] = []

    for path in files:
        text = path.read_text(encoding="utf-8")
        lower = text.lower()
        rel = path.relative_to(ROOT)
        for banned in BANNED_COMPLIANCE_TERMS:
            if banned in lower:
                violations.append(f"{rel} contains banned compliance term {banned!r}")
        if path.suffix == ".py":
            for pattern in DISALLOWED_TLS_PATTERNS:
                if pattern in text:
                    violations.append(f"{rel} contains insecure TLS pattern {pattern!r}")

    assert violations == []

    for suffix in ALLOWED_ACADEMIC_SUFFIXES:
        low = suffix.lower()
        assert "*" not in low and "/" not in low and low != "localhost"
        for banned in BANNED_COMPLIANCE_TERMS:
            assert banned not in low

    # Verify Bearer token validation uses constant-time hmac.compare_digest
    sec_tree = ast.parse((PACKAGE_DIR / "common" / "security.py").read_text(encoding="utf-8"))
    verify_fn = next(
        node for node in sec_tree.body if isinstance(node, ast.FunctionDef) and node.name == "verify_bearer_header"
    )
    calls_compare_digest = any(
        isinstance(node, ast.Attribute) and node.attr == "compare_digest"
        for node in ast.walk(verify_fn)
    )
    assert calls_compare_digest, "verify_bearer_header must use hmac.compare_digest"


def test_no_hardcoded_personal_paths_or_private_keys() -> None:
    """Enforce zero hardcoded personal home paths or private keys across code, scripts, tests, and configs."""
    scan_dirs = [PACKAGE_DIR, ROOT / "scripts", ROOT / "tests", ROOT / "integrations", ROOT / ".github"]
    scan_exts = {".py", ".sh", ".toml", ".json", ".yml", ".yaml", ".example"}
    self_path = Path(__file__).resolve()
    violations: list[str] = []

    candidates: list[Path] = [ROOT / "pyproject.toml"]
    for base in scan_dirs:
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            if path.resolve() == self_path:
                continue
            if path.suffix in scan_exts or path.parent == ROOT / "scripts":
                candidates.append(path)

    for path in candidates:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT)
        if m := PERSONAL_PATH_RE.search(text):
            violations.append(f"{rel} contains hardcoded personal path {m.group(0)!r}")
        if PRIVATE_KEY_RE.search(text):
            violations.append(f"{rel} contains embedded private key block")

    assert violations == []


def test_plugin_metadata_and_install_script_references() -> None:
    plugin_dir = ROOT / "integrations" / "antigravity" / "zotero"
    plugin_meta = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
    assert plugin_meta["name"] == "zotero"
    assert (plugin_dir / plugin_meta["logo"]).is_file()

    mcp_cfg = json.loads((plugin_dir / "mcp_config.json").read_text(encoding="utf-8"))
    assert "mcpServers" in mcp_cfg and "library" in mcp_cfg["mcpServers"]

    install_text = (ROOT / "scripts" / "install-server.sh").read_text(encoding="utf-8")
    for rel_script in re.findall(r"\$\{ROOT_DIR\}/(scripts/[A-Za-z0-9._/-]+)", install_text):
        assert (ROOT / rel_script).is_file(), f"install-server.sh references missing file: {rel_script}"
    for line in install_text.splitlines():
        if "SKILL.md" in line:
            continue
        for rel_plugin in re.findall(r"\$\{SRC_PLUGIN\}/([A-Za-z0-9._/-]+)", line):
            assert (plugin_dir / rel_plugin).is_file(), f"install-server.sh references missing plugin file: {rel_plugin}"


def test_markdown_relative_links_resolve() -> None:
    """Catch stale/broken relative links in repository Markdown files."""
    broken: list[str] = []
    for md_path in sorted(ROOT.rglob("*.md")):
        if any(part in {".git", ".pytest_cache", ".ruff_cache", "zotero_paper_bridge.egg-info"} for part in md_path.parts):
            continue
        text = md_path.read_text(encoding="utf-8")
        # Strip fenced code blocks before checking links
        stripped = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        targets = MD_LINK_RE.findall(stripped) + HTML_REF_RE.findall(stripped)
        for target in targets:
            clean = target.strip().split("#", 1)[0].split("?", 1)[0]
            if not clean or clean.startswith(("http://", "https://", "mailto:", "#")):
                continue
            resolved = (md_path.parent / clean).resolve()
            if not resolved.exists():
                broken.append(f"{md_path.relative_to(ROOT)} -> {target}")

    assert broken == []


def test_typed_models_reject_invalid_modes_and_statuses() -> None:
    assert IngestRequest(identifier="  2401.12345  ").identifier == "2401.12345"
    assert IngestRequest(identifier="   \t\n  ").identifier == ""

    with pytest.raises(ValueError, match="Invalid ingest mode"):
        IngestRequest.from_dict({"identifier": "2401.12345", "mode": "parallel"})

    with pytest.raises(ValueError, match="Invalid queue status"):
        QueueEntry.from_dict({"task_id": "q-1", "identifier": "2401.12345", "status": "bogus"})


def test_no_cross_module_private_imports() -> None:
    """Block importing private _-prefixed symbols across sibling modules in paper_bridge."""
    violations: list[str] = []
    for py_file in sorted(PACKAGE_DIR.rglob("*.py")):
        rel = py_file.relative_to(ROOT)
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(rel))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name.startswith("_") and not (
                        alias.name.startswith("__") and alias.name.endswith("__")
                    ):
                        violations.append(f"{rel}:{node.lineno} imports private symbol {alias.name!r}")
    assert violations == []


def test_cli_help_documents_core_contracts() -> None:
    server_parser = server_cli.build_parser()
    helper_parser = helper_cli.build_parser()
    assert "paper-bridge" in server_parser.format_help()
    assert "paper-bridge-helper" in helper_parser.format_help()
    # Ensure subcommand parsers build cleanly with self-describing descriptions
    subparsers_actions = [a for a in server_parser._actions if getattr(a, "choices", None)]
    assert subparsers_actions
    choices = subparsers_actions[0].choices
    assert "always prints valid json" in choices["health"].format_help().lower()
    assert "pdf_attached" in choices["add"].format_help()
    assert "completed_with_errors" in choices["batch"].format_help()


def test_background_daemon_templates_are_hardened_and_low_power() -> None:
    """Verify Linux systemd and macOS LaunchAgent templates keep 0077 umask and low-power directives."""
    systemd_text = (ROOT / "scripts" / "paper-bridge-helper.service.example").read_text(encoding="utf-8")
    for expected in ("UMask=0077", "Nice=10", "IOSchedulingClass=idle", "TimerSlackNSec=500ms"):
        assert expected in systemd_text, f"Missing {expected!r} in systemd service template"

    plist_path = ROOT / "scripts" / "com.shuieng.paper-bridge-helper.plist.example"
    plist_data = plistlib.loads(plist_path.read_bytes())
    assert plist_data["Label"] == "com.shuieng.paper-bridge-helper"
    assert plist_data["RunAtLoad"] is True
    assert plist_data["KeepAlive"] is True
    assert plist_data["ProcessType"] == "Background"
    assert plist_data["LowPriorityBackgroundIO"] is True
    assert plist_data["Umask"] == 0o077
