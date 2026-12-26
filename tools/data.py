"""Merge or clean CSV, format JSON, compare text and track personal inventory."""

import argparse
import csv
import difflib
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def csv_rows(sources, clean):
    header = None
    for source in sources:
        with source.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            first = True
            for row in reader:
                if clean:
                    row = [value.strip() for value in row]
                    if not any(row):
                        continue
                if first:
                    first = False
                    if not row or not all(row) or len(set(row)) != len(row):
                        raise ValueError(f'{source}: expected unique, nonempty column names')
                    if header is None:
                        header = row
                        yield row
                    elif row != header:
                        raise ValueError(f'{source}: headers differ')
                elif len(row) != len(header):
                    raise ValueError(f'{source}:{reader.line_num}: wrong column count')
                else:
                    yield row
            if first:
                raise ValueError(f'{source}: missing header')


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate JSON key')
    return result


def inventory(args):
    if not args.query.strip():
        raise ValueError('Enter a name or search term')
    if args.command == 'add':
        if args.quantity < 1:
            raise ValueError('Quantity must be positive')
        database = str(args.database)
    else:
        database = args.database.resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(database, uri=args.command == 'search')) as db, db:
        if args.command == 'add':
            db.execute('CREATE TABLE IF NOT EXISTS inventory '
                       '(name TEXT, quantity INTEGER, location TEXT)')
            db.execute('INSERT INTO inventory (name, quantity, location) VALUES (?, ?, ?)',
                       (args.query.strip(), args.quantity, args.location))
        else:
            for row in db.execute('SELECT name, quantity, location FROM inventory '
                                  'WHERE instr(lower(name), lower(?)) OR '
                                  'instr(lower(location), lower(?)) ORDER BY name',
                                  (args.query, args.query)):
                print(*row, sep='\t')


def process(args):
    if args.command in ('add', 'search'):
        inventory(args)
        return
    inputs = [args.source] if args.command == 'json' else args.sources
    for source in inputs:
        if not source.is_file():
            raise ValueError(f'Not a file: {source}')
    with args.output.open('x', encoding='utf-8', newline='') as out:
        try:
            if args.command in ('merge', 'clean'):
                csv.writer(out).writerows(csv_rows(args.sources, args.command == 'clean'))
            elif args.command == 'json':
                data = json.loads(args.source.read_text(encoding='utf-8-sig'),
                                  object_pairs_hook=unique_object)
                json.dump(data, out, ensure_ascii=False, indent=2, allow_nan=False)
                out.write('\n')
            else:
                before, after = args.sources
                lines = [p.read_text(encoding='utf-8-sig').splitlines(True) for p in args.sources]
                for line in difflib.unified_diff(*lines, str(before), str(after)):
                    out.write(line)
                    if not line.endswith('\n'):
                        out.write('\n\\ No newline at end of file\n')
            out.flush()
        except BaseException:
            out.close()
            args.output.unlink()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('merge', 'clean', 'json', 'diff'):
        cmd = commands.add_parser(name)
        if name == 'json':
            cmd.add_argument('source', type=Path)
        else:
            cmd.add_argument('sources', type=Path, nargs={'merge': '+', 'clean': 1, 'diff': 2}[name])
        cmd.add_argument('output', type=Path)
    for name in ('add', 'search'):
        cmd = commands.add_parser(name)
        cmd.add_argument('database', type=Path)
        cmd.add_argument('query', metavar='name' if name == 'add' else 'term')
        if name == 'add':
            cmd.add_argument('--quantity', type=int, default=1)
            cmd.add_argument('--location', default='')
    try:
        process(parser.parse_args())
    except (OSError, ValueError, OverflowError, csv.Error, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
