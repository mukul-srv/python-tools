# Local media and document commands

From the repository root, run `python -m pip install -r requirements-media.txt` for images and documents. FFmpeg needs no Python packages. Install `ffmpeg` for media and `tesseract` with your language data for OCR; put those executables on PATH.

Use new output names in existing folders. Split creates a new directory. Existing outputs are refused. After a write error, check for incomplete files before retrying.

## Images

```powershell
python tools/images.py resize photo.jpg small.png --size 800 600
python tools/images.py convert photo.png photo.jpg
python tools/images.py sheet first.jpg second.png third.webp contact.png
python tools/images.py repair photo.jpg repaired.png --mask mask.png
python tools/images.py repair photo.jpg previewed.png
```

Resize uses exact dimensions, even if that stretches the picture. Convert chooses the encoder by extension; JPEG drops transparency. Sheet uses up to four 256-pixel square cells per row. These commands use the first frame, apply EXIF orientation and work in 8-bit RGB/RGBA; do not rely on metadata preservation.

Repair fills selected pixels from neighboring colors with OpenCV, not a generative model. Small marks on uniform backgrounds work best. Supply a matching-size black mask with white over the object (any nonzero grayscale value selects; alpha is ignored). PNG output preserves unselected decoded RGBA pixels and the original alpha channel.

Without a mask, use a graphical desktop. Drag left to paint red, right to erase. Leave some background unmarked. Press `p` to preview or return to editing, `s` to save the preview, or Escape to cancel. Use lowercase keys.

## Audio and video

```powershell
python tools/media.py recording.mp4 clip.mp4 --start 12.5 --duration 30 --width 1280 --normalize
python tools/media.py interview.wav levelled.flac --normalize
```

Start and duration are seconds. Width must be even; height follows the aspect ratio. Normalize uses one-pass loudness targeting −16 LUFS, not guaranteed exact. Use width with video and normalization with audio. FFmpeg re-encodes using its default streams and codecs. Output extensions: MP4, MOV, MKV, WebM, MP3, WAV, FLAC, M4A, OGG.

## PDFs, OCR and QR

```powershell
python tools/documents.py merge first.pdf second.pdf combined.pdf
python tools/documents.py split combined.pdf pages
python tools/documents.py crop combined.pdf cropped.pdf --margin 18
python tools/documents.py text combined.pdf extracted.txt
python tools/documents.py ocr scan.png recognized.txt --lang eng
python tools/documents.py qr 'https://example.org' code.png
```

Merge follows input order. Split writes `page-0001.pdf` onward. Crop insets each visible edge by PDF points (normally 72 per inch); **cropping hides content, not redaction**. Text extracts existing PDF text to UTF-8, separating pages with form feeds. OCR accepts an image, not a scanned PDF. QR writes PNG.
