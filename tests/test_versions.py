"""Tests for scripts/versions.py — the KG / explorer / template versions an analysis ran on."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import versions as vs  # noqa: E402

RELEASE = {
    "template": {"version": "0.2.0-alpha.3", "commit": "abc1234", "released": True},
    "explorer": {"version": "0.1.0-alpha.7", "commit": "1111111", "revision": "v0.1.0-alpha.7", "released": True},
    "kg": {"version": "0.1.0-alpha.10", "built_at": "2026-12-05T09:00:00Z", "git_sha_short": "2222222",
           "deployment_role": "production", "released": True},
}
DEV = {
    "template": {"version": "0.2.0-alpha.2", "commit": "b574a58", "released": False},
    "explorer": {"version": "0.1.0-alpha.6", "commit": "2701235", "revision": "main", "released": False},
    "kg": {"version": "0.0.0-dev", "built_at": "2026-12-02T11:28:00Z", "git_sha_short": "9a70793c-dirty",
           "deployment_role": "local-dev", "released": False},
}


# ---- explorer from the installed package's direct_url.json
def test_explorer_pinned_to_a_tag_is_a_release():
    d = {"vcs_info": {"commit_id": "1111111abcdef", "requested_revision": "v0.1.0-alpha.7"}}
    assert vs.explorer_from_direct_url(d, "0.1.0-alpha.7") == {
        "version": "0.1.0-alpha.7", "commit": "1111111", "revision": "v0.1.0-alpha.7", "released": True}


def test_explorer_on_a_branch_is_not_a_release():
    d = {"vcs_info": {"commit_id": "2701235fe610b", "requested_revision": "main"}}
    e = vs.explorer_from_direct_url(d, "0.1.0-alpha.6")
    assert (e["commit"], e["revision"], e["released"]) == ("2701235", "main", False)


def test_explorer_without_vcs_info_is_not_a_release():
    e = vs.explorer_from_direct_url(None, "0.1.0-alpha.6")
    assert (e["commit"], e["released"]) == (None, False)


# ---- KG from kg_release_info
@pytest.mark.parametrize("kg, released", [
    ({"version": "0.1.0-alpha.10", "git_sha_short": "2222222", "deployment_role": "production"}, True),
    ({"version": "0.0.0-dev", "git_sha_short": "2222222", "deployment_role": "production"}, False),
    ({"version": "0.1.0-alpha.10", "git_sha_short": "2222222-dirty", "deployment_role": "production"}, False),
    ({"version": "0.1.0-alpha.10", "git_sha_short": "2222222", "deployment_role": "local-dev"}, False),
])
def test_kg_is_a_release_only_when_versioned_clean_and_production(kg, released):
    assert vs.kg_from_release_info({"kg": dict(kg, built_at="2026-12-05T09:00:00Z")})["released"] is released


# ---- the Methods sentence
def test_methods_sentence_for_released_versions():
    assert vs.methods_sentence(RELEASE) == (
        "Data were retrieved from the multiomics knowledge graph release 0.1.0-alpha.10 "
        "(built 2026-12-05) with multiomics-explorer 0.1.0-alpha.7, "
        "using the Spock research template 0.2.0-alpha.3.")


def test_methods_sentence_names_commits_for_development_builds():
    s = vs.methods_sentence(DEV)
    assert "a development build of the multiomics knowledge graph (built 2026-12-02, commit 9a70793c-dirty)" in s
    assert "multiomics-explorer 0.1.0-alpha.6 (commit 2701235)" in s
    assert "Spock research template 0.2.0-alpha.2 (commit b574a58)" in s


# ---- command line
def test_cli_writes_json_and_prints_the_sentence(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(vs, "collect", lambda: DEV)
    out = tmp_path / "methods" / "versions.json"
    assert vs.main(["--out", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8")) == DEV
    assert "development build" in capsys.readouterr().out


# ---- data sources (database and tool versions, kept beside the KG version)
def test_data_sources_keep_id_name_and_version_only():
    report = {"data_sources": [
        {"source": "cyanorak", "name": "Cyanorak", "version": "2.1", "scope": "x", "url": "u", "dois": ["d"]},
        {"source": "kegg", "name": "KEGG", "version": None, "dois": []},
    ]}
    assert vs.data_sources_from_release_info(report) == [
        {"source": "cyanorak", "name": "Cyanorak", "version": "2.1"},
        {"source": "kegg", "name": "KEGG", "version": None},
    ]


def test_data_sources_absent_on_an_older_explorer():
    assert vs.data_sources_from_release_info({"kg": {}}) == []
