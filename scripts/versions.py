"""The versions an analysis ran on: KG build, explorer, Spock template.

Prints them as JSON plus the sentence for paper.md Methods, and with --out
writes the JSON (kg-coder records it in each milestone's run-manifest):

  uv run python scripts/versions.py
  uv run python scripts/versions.py --out analyses/<slug>/<milestone>/versions.json

A release is named by its version; anything else (a KG dev build, an explorer
on a branch, a template with unreleased commits) is also named by its commit,
so the numbers can be traced to the code and data that made them.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def explorer_from_direct_url(direct_url: dict | None, version: str) -> dict:
    """Explorer version and commit from the installed package's direct_url.json."""
    vcs = (direct_url or {}).get("vcs_info") or {}
    commit = (vcs.get("commit_id") or "")[:7] or None
    revision = vcs.get("requested_revision")
    released = bool(revision and revision.startswith("v") and commit)
    return {"version": version, "commit": commit, "revision": revision, "released": released}


def kg_from_release_info(report: dict) -> dict:
    """KG identity from kg_release_info: a release is versioned, clean and production."""
    kg = report.get("kg") or {}
    version = kg.get("version") or "unknown"
    sha = kg.get("git_sha_short") or None
    role = kg.get("deployment_role") or None
    released = (role == "production" and "dev" not in version and version != "unknown"
                and bool(sha) and not sha.endswith("-dirty"))
    return {"version": version, "built_at": kg.get("built_at"), "git_sha_short": sha,
            "deployment_role": role, "released": released}


def data_sources_from_release_info(report: dict) -> list[dict]:
    """Database and tool versions (id, name, version) from kg_release_info's data_sources.

    Citations are not kept here: scripts/build_references.py fetches them for the
    sources the analysis names. An explorer without data_sources gives [].
    """
    return [{"source": s.get("source"), "name": s.get("name"), "version": s.get("version")}
            for s in report.get("data_sources") or []]


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip() or None
    except (OSError, subprocess.CalledProcessError):
        return None


def template_info() -> dict:
    """Template VERSION; released only when HEAD is its tag and the tree is clean."""
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    commit = _git("rev-parse", "--short=7", "HEAD")
    at_tag = _git("describe", "--tags", "--exact-match", "HEAD") == f"v{version}"
    clean = _git("status", "--porcelain", "--untracked-files=no") is None
    return {"version": version, "commit": commit, "released": at_tag and clean}


def collect() -> dict:
    """All three, live (the KG call needs the credentials in .env)."""
    from importlib.metadata import distribution
    import multiomics_explorer as me
    report = me.kg_release_info()
    dist = distribution("multiomics-explorer")
    direct = dist.read_text("direct_url.json")
    explorer = explorer_from_direct_url(json.loads(direct) if direct else None,
                                        report.get("explorer_version") or dist.version)
    return {"template": template_info(), "explorer": explorer, "kg": kg_from_release_info(report),
            "data_sources": data_sources_from_release_info(report)}


def methods_sentence(v: dict) -> str:
    """One sentence for paper.md Methods."""
    kg, ex, tp = v["kg"], v["explorer"], v["template"]
    built = (kg.get("built_at") or "")[:10] or "unknown date"
    if kg["released"]:
        kg_part = f"the multiomics knowledge graph release {kg['version']} (built {built})"
    else:
        kg_part = f"a development build of the multiomics knowledge graph (built {built}, commit {kg['git_sha_short']})"
    ex_part = f"multiomics-explorer {ex['version']}" + ("" if ex["released"] else f" (commit {ex['commit']})")
    tp_part = f"the Spock research template {tp['version']}" + ("" if tp["released"] else f" (commit {tp['commit']})")
    return f"Data were retrieved from {kg_part} with {ex_part}, using {tp_part}."


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, help="write the versions as JSON here")
    args = ap.parse_args(argv)
    v = collect()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(v, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(v, indent=2))
    print()
    print(methods_sentence(v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
