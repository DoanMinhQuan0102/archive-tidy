from archive_tidy.cli import main
from archive_tidy.cleanup import find_old_copies


def make(folder, *names):
    for name in names:
        (folder / name).mkdir()


def test_keeps_the_newest_copy(tmp_path):
    make(tmp_path, "2026-01-01_a", "2026-03-01_a", "2026-02-01_a", "2026-01-01_b", "a", "2026-99-99_a")
    assert [p.name for p in find_old_copies(tmp_path)] == ["2026-01-01_a", "2026-02-01_a"]


def test_deletes_only_when_told_to(tmp_path):
    make(tmp_path, "2026-01-01_a", "2026-02-01_a")
    main(["clean", str(tmp_path)])
    assert len(list(tmp_path.iterdir())) == 2
    main(["clean", str(tmp_path), "--delete"])
    assert [p.name for p in tmp_path.iterdir()] == ["2026-02-01_a"]
