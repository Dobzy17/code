import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from sauvegarde import create, verify


def _fake_root(tmp_path):
    root = tmp_path / "trading"
    (root / "state").mkdir(parents=True)
    for f in ("portfolio.json", "journal.csv", "equity.csv"):
        (root / "state" / f).write_text("x")
    (root / "LECONS.md").write_text("leçons")
    return root


def test_roundtrip_ok(tmp_path):
    out = create(tmp_path / "bk", root=_fake_root(tmp_path), day="2026-12-11")
    assert verify(out) == []
    with tarfile.open(out) as t:
        assert "state/portfolio.json" in t.getnames() and "LECONS.md" in t.getnames()


def test_tampering_detected(tmp_path):
    out = create(tmp_path / "bk", root=_fake_root(tmp_path), day="2026-12-11")
    with open(out, "ab") as f:
        f.write(b"corruption")
    assert any("EMPREINTE" in x for x in verify(out))


def test_missing_essential_file(tmp_path):
    root = _fake_root(tmp_path)
    (root / "state" / "journal.csv").unlink()
    out = create(tmp_path / "bk", root=root, day="2026-12-11")
    assert any("journal.csv" in x for x in verify(out))
