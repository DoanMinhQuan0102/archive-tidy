from datetime import date

from archive_tidy.extract import extract, extract_all, find_archives


def touch(folder, *names):
    for name in names:
        (folder / name).touch()


def fake_unrar(correct):
    """Behaves like unrar: writes files even when the password turns out to be wrong."""
    def run(archive, destination, password):
        (destination / ("good.txt" if password == correct else "broken.txt")).touch()
        return password == correct
    return run


def quiet(_):
    pass


def test_groups_parts_in_number_order(tmp_path):
    touch(tmp_path, "one.rar", "notes.txt", *(f"big.part{n}.rar" for n in range(1, 12)))
    archives, incomplete = find_archives(tmp_path)
    assert [a.name for a in archives] == ["big", "one"]
    assert archives[0].files[1].name == "big.part2.rar"
    assert incomplete == []


def test_reports_a_missing_part(tmp_path):
    touch(tmp_path, "big.part1.rar", "big.part3.rar")
    assert find_archives(tmp_path) == ([], ["big"])


def test_failed_attempts_leave_no_files(tmp_path):
    touch(tmp_path, "a.rar")
    [archive], _ = find_archives(tmp_path)
    target = extract(archive, tmp_path, ["no", "yes"], fake_unrar("yes"), date(2026, 1, 2))
    assert target.name == "2026-01-02_a"
    assert [p.name for p in target.iterdir()] == ["good.txt"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["2026-01-02_a", "a.rar"]


def test_archives_are_kept_by_default(tmp_path):
    touch(tmp_path, "a.rar")
    assert extract_all(tmp_path, log=quiet, unrar=fake_unrar(None)) == []
    assert (tmp_path / "a.rar").exists()


def test_deletes_only_what_was_extracted(tmp_path):
    touch(tmp_path, "a.part1.rar", "a.part2.rar", "ab.part1.rar", "ab.part3.rar")
    assert extract_all(tmp_path, delete_archives=True, log=quiet, unrar=fake_unrar(None)) == ["ab"]
    assert sorted(p.name for p in tmp_path.glob("*.rar")) == ["ab.part1.rar", "ab.part3.rar"]


def test_failed_archive_is_never_deleted(tmp_path):
    touch(tmp_path, "a.rar")
    assert extract_all(tmp_path, ["no"], delete_archives=True, log=quiet, unrar=fake_unrar("yes")) == ["a"]
    assert (tmp_path / "a.rar").exists()
