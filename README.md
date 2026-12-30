# archive-tidy

**Turn a messy folder of archives into tidy, dated folders.**

```text
Backup.part1.rar
Backup.part2.rar    ->   2026-01-31_Backup/
Notes.rar           ->   2026-01-31_Notes/
```

## The problem

Unpacking one archive is easy. Unpacking a whole folder of them is tedious: find the first part of each set, extract it, name the folder, clean up, repeat. It is boring, repeated work.

## My solution

I noticed the pattern, so I automated it.

I like starting this way: a small problem I really have, and the simplest tool that fixes it. It began as a notebook that only had to work for me. This is the version rebuilt so that other people can use it too.

## Try it

You need Python 3.10+ and `unrar` (`sudo apt install unrar` on Ubuntu). On Windows, WinRAR includes `UnRAR.exe`; add its folder to your PATH. I have only tested on Linux so far.

```bash
pip install git+https://github.com/DoanMinhQuan0102/archive-tidy

archive-tidy extract my-folder    # extract every archive in the folder
archive-tidy clean my-folder      # list older copies of the same folder
```

| Option | What it does |
|---|---|
| `extract --ask-password` | Asks for an archive password without showing it |
| `extract --delete-archives` | Deletes each archive once it has extracted cleanly |
| `clean --delete` | Permanently deletes the older copies |

No terminal? Use the [Colab notebook](notebooks/colab.ipynb), which works straight on Google Drive.

## How it works

| What can go wrong | What the code does |
|---|---|
| `part10` sorts before `part2` | Orders parts by number, and reports gaps before extracting |
| A failed attempt can leave broken files behind | Runs every attempt in its own scratch folder, and keeps only a clean result |
| The same archive gets extracted twice | Dates each folder, so older copies are easy to find |
| Automatic cleaning is one bug away from losing data | Deletes nothing unless you ask |

The tests cover these cases: `pip install -e ".[dev]" && pytest`.

## Limits

- It only handles `.rar` archives for now.
- It does not guess or bypass passwords.

## Next

- [ ] ZIP and 7z archives
- [ ] Watch a folder and extract new archives as they arrive

---

Built by [Quan](https://github.com/DoanMinhQuan0102), who is studying statistical data science in Dublin and automating the dull parts of life along the way.
