# Files and study tools

Run from the repository root with Python 3.12+. No packages required.

## Find copies and make a backup

```powershell
python tools/files.py duplicates Notes
python tools/files.py backup Notes Notes.zip
python tools/unzip.py Archives Restored
```

The duplicate report compares file contents by SHA-256, not by name. It never deletes anything. Backup walks subfolders and writes a new ZIP outside the source. It skips links and empty directories. Check that the ZIP opens before relying on it. Extraction processes every ZIP directly in `Archives`; [limits and folder rules](data.md#extract-a-folder-of-zips).

## Sort or prefix a batch

```powershell
python tools/files.py organize Downloads
python tools/files.py rename Photos trip-
```

Review the proposed moves. Repeat **one** command with `--apply` to execute it. Organize moves `report.PDF` into `pdf/` and extensionless files into `other/`. Rename adds a prefix: `001.jpg` becomes `trip-001.jpg`. Both operate only on immediate files. They require hard-link support (for example NTFS). Existing targets stop the batch before moves begin. Interruptions can leave a partially moved batch; check the folder before retrying.

## Make a syllabus checklist

Save the syllabus as UTF-8 text with one topic per line. Keep Markdown headings for unit names. For PDFs with selectable text, [extract the text](media.md#pdfs-ocr-and-qr) first and fix wrapped lines.

```powershell
python tools/syllabus2list.py syllabus.txt study.md
```

Input:

```text
# Unit 1
1. Sorting
• Binary search
```

Output:

```markdown
# Unit 1
- [ ] Sorting
- [ ] Binary search
```

The script skips blank lines and refuses to replace an existing checklist, so your checked items survive a rerun.
