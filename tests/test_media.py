import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / 'tools'


class MediaTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cli(self, name, *args, fail=False):
        result = subprocess.run([sys.executable, TOOLS / f'{name}.py', *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2 if fail else 0, result.stderr)

    @unittest.skipUnless(importlib.util.find_spec('cv2') and importlib.util.find_spec('PIL'), 'Install media requirements')
    def test_images(self):
        from PIL import Image

        source = Image.new('RGBA', (20, 20), (100, 100, 100, 220))
        source.putpixel((10, 10), (255, 0, 0, 123))
        source.save(self.root / 'photo.png')
        mask = Image.new('L', source.size)
        mask.putpixel((10, 10), 255)
        mask.save(self.root / 'mask.png')
        self.cli('images', 'repair', 'photo.png', 'fixed.png', '--mask', 'mask.png')
        with Image.open(self.root / 'fixed.png') as fixed:
            self.assertLess(fixed.getpixel((10, 10))[0], 110)
            self.assertEqual(fixed.getpixel((10, 10))[3], 123)
            fixed.putpixel((10, 10), source.getpixel((10, 10)))
            self.assertEqual(fixed.tobytes(), source.tobytes())
        self.cli('images', 'resize', 'photo.png', 'small.png', '--size', '10', '8')
        self.cli('images', 'convert', 'small.png', 'small.jpg')
        self.cli('images', 'sheet', 'small.jpg', 'photo.png', 'sheet.png')
        for name, size in [('small.jpg', (10, 8)), ('sheet.png', (512, 256))]:
            with Image.open(self.root / name) as image:
                self.assertEqual(image.size, size)
        self.cli('images', 'convert', 'small.jpg', 'photo.png', fail=True)

    @unittest.skipUnless(importlib.util.find_spec('pypdf'), 'Install media requirements')
    def test_pdf(self):
        from pypdf import PdfReader, PdfWriter

        writer = PdfWriter()
        writer.add_blank_page(100, 200)
        writer.write(str(self.root / 'a.pdf'))
        self.cli('documents', 'merge', 'a.pdf', 'a.pdf', 'both.pdf')
        self.cli('documents', 'crop', 'both.pdf', 'crop.pdf', '--margin', '10')
        self.cli('documents', 'split', 'crop.pdf', 'parts')
        page = PdfReader(self.root / 'parts/page-0002.pdf').pages[0]
        self.assertEqual(list(page.cropbox), [10, 10, 90, 190])
        self.cli('documents', 'split', 'crop.pdf', 'parts', fail=True)
        self.cli('documents', 'text', 'both.pdf', 'text.txt')
        self.assertIn('\f', (self.root / 'text.txt').read_text())
        self.cli('documents', 'crop', 'a.pdf', 'invalid.pdf', '--margin', '50', fail=True)
        self.assertFalse((self.root / 'invalid.pdf').exists())

    @unittest.skipUnless(importlib.util.find_spec('qrcode') and importlib.util.find_spec('pypdf'), 'Install media requirements')
    def test_qr(self):
        self.cli('documents', 'qr', 'hello', 'code.png')
        self.assertTrue((self.root / 'code.png').read_bytes().startswith(b'\x89PNG'))

    @unittest.skipUnless(shutil.which('ffmpeg'), 'Requires FFmpeg')
    def test_trim_normalize(self):
        with wave.open(str(self.root / 'in.wav'), 'wb') as audio:
            audio.setparams((1, 2, 8000, 0, 'NONE', 'NONE'))
            audio.writeframes(bytes(16000))
        self.cli('media', 'in.wav', 'out.wav', '--duration', '0.5', '--normalize')
        self.assertGreater((self.root / 'out.wav').stat().st_size, 1000)
        self.cli('media', 'in.wav', 'out.wav', fail=True)
