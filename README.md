<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/still.svg">
  <img src="docs/toolkit.svg" width="100%" alt="Repair a photo locally with a Python script">
</picture>

# Python Tools

I wanted to fix a photo, split a PDF or sort a folder without signing up for a website or installing a different app for every job. This is my collection of small Python scripts for doing that work locally.

## Find a tool

Use Python 3.12 or newer. Run commands from the repository root. Each linked guide has examples. Start with copies of important files.

| I want to… | Start here |
| --- | --- |
| Find duplicate files, rename a batch, sort by extension or make a ZIP | [Files](docs/files.md) |
| Unpack a folder of ZIPs | [Batch extraction](docs/data.md) |
| Turn syllabus topics into a checklist | [Study](docs/files.md) |
| Merge or clean CSVs, format JSON, compare text, search an inventory | [Data](docs/data.md) |
| Erase a blemish, resize photos, convert formats or make a contact sheet | [Images](docs/media.md#images) |
| Merge, split, crop or read PDFs, scan text or make QR codes | [Documents](docs/media.md#pdfs-ocr-and-qr) |
| Trim a recording, resize video or normalize audio | [Media](docs/media.md#audio-and-video) |
| Export slides in bulk | [PowerPoint](#powerpoint-to-pdf) |

Files, study and data need only Python. Images and documents use optional packages. OCR needs Tesseract, audio and video use FFmpeg, and slide export still needs PowerPoint. A shared desktop launcher is planned; the photo repair tool already has a visual editor.

## Try it: remove a mark from a photo

```powershell
python -m pip install -r requirements-media.txt
python tools/images.py repair photo.jpg repaired.png
```

Paint over the mark, press `p` to preview and `s` to save a new PNG. Press Escape to cancel. The tool fills the selection from nearby pixels. It works best on small scratches or spots; a large object against a patterned background can leave a visible seam.

## PowerPoint to PDF

Convert a folder of PowerPoint decks to individual PDFs in one run. [The batch script](tools/ppt2pdf_batch.py) uses your desktop copy of PowerPoint to export each file.

```text
C:\Slides\                  C:\Exports\
├── lecture.pptx  ────────► lecture.pdf
├── review.pptx   ────────► review.pdf
└── archive\                (subfolders skipped)
```

### Requirements

- Windows
- Microsoft PowerPoint installed
- Python 3.x
- `pywin32` package

### Install dependencies

From the repository root in PowerShell:

```powershell
python -m pip install -r requirements.txt
```

### Usage

Set the two paths at the bottom of `tools/ppt2pdf_batch.py`. Choose a separate, empty output folder. The script creates it if needed.

```python
input_folder = r"C:\path\to\your\pptx_files"
output_folder = r"C:\path\to\save\pdfs"
```

Save your work and close PowerPoint first. The script quits PowerPoint when the batch ends.

```powershell
python tools/ppt2pdf_batch.py
```

Use lowercase `.pptx` extensions. The script detects uppercase extensions too, but only replaces lowercase `.pptx` when naming the PDF. Check the console for errors: if one deck fails to open or export, the script tries the next one.