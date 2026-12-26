![Python Tools: PowerPoint exports slide decks as separate PDFs](docs/batch.svg)

# Python Tools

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