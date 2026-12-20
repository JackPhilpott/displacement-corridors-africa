import hashlib

import pytest

from corridors import download as D


def entry(file="unhcr/a.csv", sha="ab" * 32, n="10"):
    return {
        "source": "unhcr",
        "file": file,
        "url": "https://x/a.csv",
        "bytes": n,
        "sha256": sha,
        "retrieved_utc": "2026-12-20T00:00:00Z",
        "note": "",
    }


def test_sha256_file_matches_hashlib(tmp_path):
    p = tmp_path / "f.bin"
    p.write_bytes(b"hello world" * 1000)
    assert D.sha256_file(p, chunk_size=7) == hashlib.sha256(b"hello world" * 1000).hexdigest()


def test_manifest_round_trip_sorted_with_lf_endings(tmp_path):
    path = tmp_path / "manifest.csv"
    rows = {"b.csv": entry("b.csv"), "a.csv": entry("a.csv")}
    D.write_manifest(rows, path)
    raw = path.read_bytes()
    assert b"\r\n" not in raw
    assert raw.splitlines()[1].startswith(b"unhcr,a.csv")
    assert D.read_manifest(path) == {k: rows[k] for k in ["a.csv", "b.csv"]}


def test_read_manifest_missing_file_is_empty(tmp_path):
    assert D.read_manifest(tmp_path / "none.csv") == {}


def test_check_pin_pins_a_new_file():
    m = {}
    r = D.check_pin(m, entry())
    assert r.status == "pinned" and m["unhcr/a.csv"]["sha256"] == "ab" * 32


def test_check_pin_matches_case_insensitively():
    m = {"unhcr/a.csv": entry(sha="AB" * 32)}
    assert D.check_pin(m, entry(sha="ab" * 32)).status == "match"


def test_check_pin_mismatch_leaves_manifest_alone():
    m = {"unhcr/a.csv": entry(sha="ab" * 32)}
    r = D.check_pin(m, entry(sha="cd" * 32))
    assert r.status == "mismatch" and "--repin" in r.message
    assert m["unhcr/a.csv"]["sha256"] == "ab" * 32


def test_check_pin_repin_replaces_entry():
    m = {"unhcr/a.csv": entry(sha="ab" * 32)}
    assert D.check_pin(m, entry(sha="cd" * 32), repin=True).status == "repinned"


def test_unpinned_files_flags_missing_and_changed(tmp_path):
    good = tmp_path / "good.csv"
    good.write_bytes(b"x")
    changed = tmp_path / "changed.csv"
    changed.write_bytes(b"y")
    manifest = {
        "good.csv": entry("good.csv", sha=hashlib.sha256(b"x").hexdigest()),
        "changed.csv": entry("changed.csv", sha="ab" * 32),
    }
    assert D.unpinned_files(["good.csv", "changed.csv", "missing.csv"], manifest, raw=tmp_path) == [
        "changed.csv",
        "missing.csv",
    ]


def test_find_resource_picks_the_named_file():
    package = {
        "success": True,
        "result": {
            "name": "ds",
            "resources": [{"name": "a", "url": "https://x/a"}, {"name": "b", "url": "https://x/b"}],
        },
    }
    assert D.find_resource(package, "b")["url"] == "https://x/b"
    with pytest.raises(ValueError, match="found 0"):
        D.find_resource(package, "c")


def test_api_url_sends_booleans_in_lowercase_and_pages():
    url = D.api_url("https://api/x/", {"coo_all": True, "cf_type": "ISO"}, 3, 500)
    assert url == "https://api/x/?coo_all=true&cf_type=ISO&page=3&limit=500"


def test_flatten_pages_keeps_row_order_and_unions_columns():
    pages = [{"items": [{"a": 1, "b": 2}]}, {"items": [{"a": 3, "c": 4}]}, {"items": []}]
    columns, rows = D.flatten_pages(pages)
    assert columns == ["a", "b", "c"]
    assert rows == [{"a": 1, "b": 2}, {"a": 3, "c": 4}]


def test_write_rows_csv_fills_missing_columns(tmp_path):
    p = tmp_path / "rows.csv"
    D.write_rows_csv(p, ["a", "b"], [{"a": 1}, {"a": 2, "b": "x"}])
    assert p.read_bytes() == b"a,b\n1,\n2,x\n"


def test_source_files_requires_a_way_to_fetch():
    config = {"sources": {"s": {"files": [{"file": "s/a.csv"}]}}}
    with pytest.raises(ValueError, match="needs a url"):
        D.source_files(config, "s")
    config = {"sources": {"s": {"base_url": "https://x/", "files": [{"file": "s/a.csv", "path": "a.csv"}]}}}
    assert D.source_files(config, "s")[0]["url"] == "https://x/a.csv"
