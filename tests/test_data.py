import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


TOOLS = Path(__file__).resolve().parents[1] / 'tools'


class DataTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, *args, tool='data', success=True):
        result = subprocess.run([sys.executable, TOOLS / f'{tool}.py', *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout

    def test_csv(self):
        (self.root / 'a').write_text(' x , y \n"a", b \n,\n')
        self.cli('clean', 'a', 'b')
        self.assertEqual((self.root / 'b').read_text(), 'x,y\na,b\n')
        self.cli('merge', 'b', 'b', 'out')
        self.assertEqual((self.root / 'out').read_text(), 'x,y\na,b\na,b\n')
        self.cli('merge', 'b', 'a', 'bad', success=False)
        self.assertFalse((self.root / 'bad').exists())

    def test_json_no_overwrite(self):
        source = self.root / 'a'
        source.write_text('{"n":1}')
        self.cli('json', 'a', 'out')
        self.cli('json', 'a', 'out', success=False)
        self.assertEqual((self.root / 'out').read_text(), '{\n  "n": 1\n}\n')
        source.write_text('{"n":1,"n":2}')
        self.cli('json', 'a', 'bad', success=False)
        self.assertFalse((self.root / 'bad').exists())

    def test_diff(self):
        (self.root / 'a').write_text('old')
        (self.root / 'b').write_text('new\n')
        self.cli('diff', 'a', 'b', 'out')
        self.assertIn('-old\n\\ No newline at end of file\n+new\n', (self.root / 'out').read_text())

    def test_inventory(self):
        self.cli('search', 'db', 'a', success=False)
        self.assertFalse((self.root / 'db').exists())
        self.cli('add', 'db', "Jo's kit", '--quantity', '2', '--location', 'Shelf')
        self.cli('add', 'db', 'Box')
        self.assertEqual(self.cli('search', 'db', 'shel'), "Jo's kit\t2\tShelf\n")
        self.assertEqual(self.cli('search', 'db', '%'), '')
        self.cli('add', 'db', 'Box', '--quantity', '0', success=False)

    def test_zip_batch(self):
        with zipfile.ZipFile(self.root / 'ok.ZIP', 'w') as archive:
            archive.writestr('dir/file', 'ok')
        for i, name in enumerate(('../escape', '/absolute', 'C:/drive', '..\\escape',
                                  'NUL.txt', 'file:stream', 'FILE')):
            with zipfile.ZipFile(self.root / f'{i}.zip', 'w') as archive:
                archive.writestr('file', 'first')
                archive.writestr(name, 'bad')
        with zipfile.ZipFile(self.root / 'link.zip', 'w') as archive:
            link = zipfile.ZipInfo('link')
            link.external_attr = stat.S_IFLNK << 16
            archive.writestr(link, '../target')
        self.cli('.', 'out', tool='unzip', success=False)
        out = self.root / 'out'
        self.assertEqual(list(out.iterdir()), [out / 'ok'])
        target = out / 'ok/dir/file'
        self.assertEqual(target.read_text(), 'ok')
        target.write_text('keep')
        self.cli('.', 'out', tool='unzip', success=False)
        self.assertEqual(target.read_text(), 'keep')
