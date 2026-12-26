"""Extract each ZIP in a folder into its own new directory."""

import argparse
import shutil
import stat
import sys
import zipfile
from pathlib import Path


def safe_parts(name):
    parts = name.split('/')
    for part in parts:
        device = part.split('.')[0].rstrip().upper()
        if (not part or part.endswith((' ', '.')) or any(c in part for c in '\\:<>"|?*')
                or any(ord(c) < 32 for c in part)
                or device in {'CON', 'PRN', 'AUX', 'NUL', 'CONIN$', 'CONOUT$'}
                or (device.startswith(('COM', 'LPT')) and device[3:] in tuple('0123456789¹²³'))):
            raise ValueError(f'Unsafe path: {name!r}')
    return parts


def extract(zip_ref, extract_folder):
    members = zip_ref.infolist()
    if len(members) > 10000 or sum(m.file_size for m in members) > 1024 ** 3:
        raise ValueError('Archive exceeds 10,000 entries or 1 GiB expanded')
    seen = set()
    extract_folder.mkdir()
    try:
        for member in members:
            name = member.orig_filename.removesuffix('/')
            path = extract_folder.joinpath(*safe_parts(name))
            if stat.S_ISLNK(member.external_attr >> 16) or name.casefold() in seen:
                raise ValueError(f'Link or duplicate: {name!r}')
            seen.add(name.casefold())
            if member.is_dir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with zip_ref.open(member) as source, path.open('xb') as output:
                    shutil.copyfileobj(source, output)
    except BaseException:
        shutil.rmtree(extract_folder)
        raise


def extract_all(source_folder, destination_folder):
    failed = False
    archives = sorted(source_folder.iterdir())
    destination_folder.mkdir(parents=True, exist_ok=True)
    for zip_path in archives:
        if not zip_path.is_file() or zip_path.suffix.lower() != '.zip':
            continue
        filename = zip_path.name

        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                safe_parts(zip_path.stem)
                extract(zip_ref, destination_folder / zip_path.stem)

            print(f"Extracted: {filename}")

        except Exception as e:
            failed = True
            print(f"Error extracting {filename}: {e}", file=sys.stderr)
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path, nargs='?')
    args = parser.parse_args()
    try:
        return extract_all(args.source, args.destination or args.source)
    except OSError as error:
        parser.error(str(error))


if __name__ == '__main__':
    sys.exit(main())
