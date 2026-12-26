import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


class FileTools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / 'notes'
        self.folder.mkdir()
        self.src = self.folder / 'a.txt'
        self.src.write_text('sample')

    def cli(self, *args, tool='files', success=True):
        script = Path(__file__).resolve().parents[1] / 'tools' / f'{tool}.py'
        run = subprocess.run([sys.executable, script, *args], cwd=self.root,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, success, run.stderr)
        self.assertNotIn('Traceback', run.stderr)
        return run.stdout

    def test_moves(self):
        self.cli('rename', 'notes', 'x-')
        self.assertTrue(self.src.exists())
        self.cli('rename', 'notes', 'x-', '--apply')
        self.cli('organize', 'notes', '--apply')
        self.assertEqual((self.folder / 'txt/x-a.txt').read_text(), 'sample')

    def test_collision(self):
        (self.folder / 'x-a.txt').write_text('other')
        self.cli('rename', 'notes', 'x-', '--apply', success=False)
        self.assertTrue(self.src.exists())

    def test_backup(self):
        (self.folder / 'copy').write_text('sample')
        self.assertIn('copy', self.cli('duplicates', 'notes'))
        self.cli('backup', 'notes', 'notes/archive.zip', success=False)
        self.cli('backup', 'notes', 'archive.zip')
        with zipfile.ZipFile(self.root / 'archive.zip') as archive:
            self.assertEqual(archive.read('a.txt'), b'sample')

    def test_topics(self):
        self.src.write_text('# Unit 1\n\n1. Sorting\n• Binary search', encoding='utf-8')
        self.cli(self.src, 'study.md', tool='syllabus2list')
        self.assertEqual((self.root / 'study.md').read_text(),
                         '# Unit 1\n- [ ] Sorting\n- [ ] Binary search\n')
        self.cli(self.src, 'study.md', tool='syllabus2list', success=False)
