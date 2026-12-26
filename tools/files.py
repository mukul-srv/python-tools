"""Local file utilities. Moves are previews unless --apply is supplied."""
import argparse
import hashlib
import os
import zipfile
from pathlib import Path


def fail(error):
    raise error


def files(root):
    for folder, dirs, names in os.walk(root, onerror=fail):
        dirs[:] = sorted(d for d in dirs if not (Path(folder) / d).is_junction())
        for name in sorted(names):
            path = Path(folder) / name
            if not path.is_symlink() and path.is_file():
                yield path


def backup(root, output):
    if output.resolve().is_relative_to(root.resolve()):
        raise ValueError('Save the ZIP outside its source folder')
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in files(root):
            archive.write(path, path.relative_to(root))


def duplicates(root):
    first = {}
    for path in files(root):
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').digest()
        original = first.setdefault(digest, path)
        if original != path:
            print(f'{original} == {path}')


def move(root, prefix, apply):
    if prefix is not None and (not prefix or any(c in prefix for c in '/\\:')):
        raise ValueError('Use a nonempty filename prefix, not a path')
    plan = []
    for src in sorted(root.iterdir()):
        if src.is_symlink() or not src.is_file():
            continue
        if prefix is None:
            folder = root / (src.suffix[1:].lower() or 'other')
            if folder.is_symlink() or folder.is_junction():
                raise ValueError(f'Linked folder: {folder}')
            dst = folder / src.name
        else:
            dst = root / (prefix + src.name)
        if dst.exists() or dst.is_symlink() or (dst.parent.exists() and not dst.parent.is_dir()):
            raise FileExistsError(f'Collision: {dst}')
        plan.append((src, dst))
    for src, dst in plan:
        print(f'{src} -> {dst}')
        if apply:
            dst.parent.mkdir(exist_ok=True)
            # Never replace a destination, even if it appeared after the preview.
            dst.hardlink_to(src)
            src.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('backup', 'duplicates', 'organize', 'rename'):
        cmd = commands.add_parser(name)
        cmd.add_argument('folder', type=Path)
        if name == 'backup':
            cmd.add_argument('output', type=Path)
        if name == 'rename':
            cmd.add_argument('prefix')
        if name in ('organize', 'rename'):
            cmd.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        if not args.folder.is_dir():
            parser.error(f'Not a folder: {args.folder}')
        if args.command == 'backup':
            backup(args.folder, args.output)
        elif args.command == 'duplicates':
            duplicates(args.folder)
        else:
            move(args.folder, getattr(args, 'prefix', None), args.apply)
    except (ValueError, OSError) as error:
        parser.error(str(error))
