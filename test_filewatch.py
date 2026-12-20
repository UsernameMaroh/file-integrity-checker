import json
from hasher import build_snapshot, save_baseline, check_integrity

def test_save_baseline_creates_json(tmp_path):
    (tmp_path / "a.txt").write_text("hello")
    baseline_file = tmp_path / "baseline.json"

    save_baseline(tmp_path, str(baseline_file))

    assert baseline_file.exists()
    data = json.loads(baseline_file.read_text())
    assert "a.txt" in data

def test_check_no_changes(tmp_path, capsys):
    folder = tmp_path / "watch"
    folder.mkdir()
    (folder / "a.txt").write_text("hello")
    baseline_file = tmp_path / "baseline.json"

    save_baseline(folder, str(baseline_file))

    assert baseline_file.exists()
    data = json.loads(baseline_file.read_text())
    assert "a.txt" in data

def test_check_no_changes(tmp_path, capsys):
    folder = tmp_path / "watch"
    folder.mkdir()
    (folder / "a.txt").write_text("hello")
    baseline_file = tmp_path / "baseline.json"

    save_baseline(folder, str(baseline_file))
    check_integrity(folder, str(baseline_file))

    output = capsys.readouterr().out
    assert "No changes detected" in output

def test_check_detects_added_file(tmp_path, capsys):
    folder = tmp_path / "watch"
    folder.mkdir()
    (folder / "a.txt").write_text("hello")
    baseline_file = tmp_path / "baseline.json"

    save_baseline(folder, str(baseline_file))
    (folder / "b.txt").write_text("new file")
    check_integrity(folder, str(baseline_file))

    output = capsys.readouterr().out
    assert "=== ADDED ===" in output
    assert "b.txt" in output


def test_check_detects_modified_file(tmp_path, capsys):
    folder = tmp_path / "watch"
    folder.mkdir()
    file_a = folder / "a.txt"
    file_a.write_text("hello")
    baseline_file = tmp_path / "baseline.json"

    save_baseline(folder, str(baseline_file))
    file_a.write_text("hello!")
    check_integrity(folder, str(baseline_file))

    output = capsys.readouterr().out
    assert "=== MODIFIED ===" in output
    assert "a.txt" in output


def test_check_detects_deleted_and_subfolder(tmp_path, capsys):
    folder = tmp_path / "watch"
    subfolder = folder / "sub"
    subfolder.mkdir(parents=True)
    file_sub = subfolder / "note.txt"
    file_sub.write_text("secret")
    baseline_file = tmp_path / "baseline.json"

    save_baseline(folder, str(baseline_file))
    file_sub.unlink()
    check_integrity(folder, str(baseline_file))

    output = capsys.readouterr().out
    assert "=== DELETED ===" in output
    assert "note.txt" in output
