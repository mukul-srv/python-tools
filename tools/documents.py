"""Work with PDFs, recognize text from images or create QR codes."""

import argparse
import math
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PyPdfError


def write_pdf(writer, output):
    with output.open('xb') as stream:
        writer.write(stream)


def process(args):
    if args.output.exists():
        raise FileExistsError(f'Output exists: {args.output}')
    if args.command == 'qr':
        import qrcode
        from qrcode.exceptions import DataOverflowError

        try:
            image = qrcode.make(args.data)
        except DataOverflowError as error:
            raise ValueError('Too much data for a QR code') from error
        with args.output.open('xb') as stream:
            image.save(stream, format='PNG')
    elif args.command == 'ocr':
        import pytesseract
        from PIL import Image, ImageOps

        with Image.open(args.source) as image:
            text = pytesseract.image_to_string(ImageOps.exif_transpose(image), lang=args.lang)
        with args.output.open('x', encoding='utf-8') as stream:
            stream.write(text)
    elif args.command == 'merge':
        writer = PdfWriter()
        for source in args.sources:
            writer.append(str(source))
        write_pdf(writer, args.output)
    else:
        reader = PdfReader(args.source)
        if args.command == 'text':
            text = '\n\f\n'.join(page.extract_text() for page in reader.pages)
            with args.output.open('x', encoding='utf-8') as stream:
                stream.write(text)
        elif args.command == 'split':
            args.output.mkdir()
            for index, page in enumerate(reader.pages, 1):
                writer = PdfWriter()
                writer.add_page(page)
                write_pdf(writer, args.output / f'page-{index:04d}.pdf')
        else:
            margin = args.margin
            if not math.isfinite(margin) or margin <= 0:
                raise ValueError('Margin must be positive')
            writer = PdfWriter()
            for page in reader.pages:
                box = page.cropbox
                if 2 * margin >= min(box.width, box.height):
                    raise ValueError('Margin would hide an entire page')
                box.lower_left = (box.left + margin, box.bottom + margin)
                box.upper_right = (box.right - margin, box.top - margin)
                writer.add_page(page)
            write_pdf(writer, args.output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('merge', 'split', 'crop', 'text', 'ocr', 'qr'):
        cmd = commands.add_parser(name)
        if name == 'merge':
            cmd.add_argument('sources', type=Path, nargs='+')
        elif name == 'qr':
            cmd.add_argument('data')
        else:
            cmd.add_argument('source', type=Path)
        cmd.add_argument('output', type=Path)
        if name == 'crop':
            cmd.add_argument('--margin', type=float, required=True, help='Points on each edge')
        if name == 'ocr':
            cmd.add_argument('--lang', default='eng')
    try:
        process(parser.parse_args())
    except (OSError, ValueError, ImportError, PyPdfError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
