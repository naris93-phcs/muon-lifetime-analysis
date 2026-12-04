"""Read-only public-tree audit plus explicit proposed staging manifest.

Does not stage, commit, push, tag or publish. Scientific/private archives are
outside the public tree and are never included in the proposed manifest.
"""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
REPORT = "docs/release/public-file-audit.json"
STAGING = "docs/release/staging-paths.txt"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def main():
    proposed = set(
        filter(
            None,
            git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split(
                "\0"
            ),
        )
    )
    proposed.update((REPORT, STAGING))
    present = sorted(name for name in proposed if (ROOT / name).is_file())
    changed = set(filter(None, git("diff", "--name-only", "-z").split("\0")))
    untracked = set(
        filter(
            None, git("ls-files", "--others", "--exclude-standard", "-z").split("\0")
        )
    )
    staging = sorted(changed | untracked | {REPORT, STAGING})
    (ROOT / STAGING).write_text("\n".join(staging) + "\n", encoding="utf-8")
    if STAGING not in present:
        present.append(STAGING)
    problems, inventory = [], []
    private_path = re.compile(
        r"[A-Za-z]:[\\/](?:Users|mnt)[\\/]|/mnt/[a-z]/Users/|/" + "home" + r"/[^/]+/"
    )
    secret = re.compile(
        r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|sk-[A-Za-z0-9]{24,}"
    )
    forbidden = {".venv", "__pycache__", ".private", "build", "dist"}
    for name in sorted(present):
        if name == REPORT:
            continue  # Avoid a circular self-hash.
        path = ROOT / name
        if (
            set(path.relative_to(ROOT).parts) & forbidden
            or any(part.endswith(".egg-info") for part in path.parts)
            or name.startswith(
                ("root_background_", "root_investigation_", "temporary_audit_")
            )
            or path.suffix.lower() in {".root", ".pyc", ".exe", ".dll", ".bundle"}
            or name.startswith(("data/raw/", "results/"))
        ):
            problems.append(f"Private/generated file proposed: {name}")
        size = path.stat().st_size
        if size > 10 * 1024 * 1024:
            problems.append(f"Large file proposed: {name}")
        if path.suffix == ".csv" and not name.startswith("docs/results/tables/"):
            problems.append(f"Non-curated CSV proposed: {name}")
        content = path.read_bytes()
        inventory.append(
            {"path": name, "bytes": size, "sha256": hashlib.sha256(content).hexdigest()}
        )
        text = None
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            try:
                text = content.decode("utf-8-sig")
            except UnicodeDecodeError:
                problems.append(f"Unexpected non-UTF8 file: {name}")
        if text is not None:
            if private_path.search(text):
                problems.append(f"Machine-specific path: {name}")
            if secret.search(text):
                problems.append(f"Potential credential: {name}")
        if path.suffix == ".svg":
            ET.fromstring(content)
        if path.suffix == ".md" and text is not None:
            links = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", text)
            links += re.findall(r'(?:src|href)="([^"]+)"', text)
            for link in links:
                if link.startswith(("http:", "https:", "mailto:")):
                    continue
                target, _, anchor = unquote(link).partition("#")
                file = path.parent / target if target else path
                if not file.exists():
                    problems.append(f"Broken link in {name}: {link}")
                elif (
                    file.is_file()
                    and file.resolve().relative_to(ROOT).as_posix() not in proposed
                ):
                    problems.append(
                        f"Linked file is ignored/not proposed: {name}: {link}"
                    )
                elif anchor and file.suffix == ".md":
                    headings = re.findall(
                        r"^#+\s+(.+)$", file.read_text(encoding="utf-8"), re.M
                    )
                    slugs = {
                        re.sub(r"[^\w\s-]", "", h.lower()).replace(" ", "-")
                        for h in headings
                    }
                    if anchor not in slugs:
                        problems.append(f"Broken anchor in {name}: {link}")
    report = {
        "public_files_audited": len(inventory),
        "proposed_staging_paths": len(staging),
        "total_public_bytes": sum(r["bytes"] for r in inventory),
        "checks": [
            "private/generated paths",
            "large files",
            "curated CSV scope",
            "UTF-8 text",
            "machine paths",
            "credential patterns",
            "SVG XML",
            "local Markdown/HTML links and anchors",
        ],
        "problems": problems,
        "files": inventory,
        "history_note": (
            "Historical raw CSVs remain in preserved Git history; "
            "working-tree removal does not rewrite it."
        ),
        "self_hash_excluded": REPORT,
    }
    (ROOT / REPORT).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {key: value for key, value in report.items() if key != "files"}, indent=2
        )
    )
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
