"""Resize, convert, arrange or locally repair images."""

import argparse
from pathlib import Path

from PIL import Image, ImageOps


def load(path):
    with Image.open(path) as source:
        return ImageOps.exif_transpose(source).convert('RGBA')


def repair(image, mask):
    import cv2
    import numpy as np

    pixels = np.array(image)
    selected = mask != 0
    if selected.shape != pixels.shape[:2] or not selected.any() or selected.all():
        raise ValueError('Select part of the image with a matching-size mask')
    filled = cv2.inpaint(pixels[:, :, :3], selected.astype('uint8'), 3, cv2.INPAINT_TELEA)
    pixels[selected, :3] = filled[selected]
    return Image.fromarray(pixels)


def brush(image):
    import cv2
    import numpy as np

    title = 'Paint: left | Erase: right | Preview/edit: P | Save preview: S | Cancel: Esc'
    original = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGBA2BGR)
    mask = np.zeros(original.shape[:2], dtype='uint8')
    preview = previous = None
    radius = max(3, min(image.size) // 50)

    def paint(event, x, y, flags, _):
        nonlocal previous
        if preview is not None or not flags & (cv2.EVENT_FLAG_LBUTTON | cv2.EVENT_FLAG_RBUTTON):
            previous = None
            return
        value = 0 if flags & cv2.EVENT_FLAG_RBUTTON else 255
        cv2.line(mask, previous or (x, y), (x, y), value, radius * 2)
        previous = (x, y)

    cv2.namedWindow(title, cv2.WINDOW_NORMAL)
    try:
        cv2.resizeWindow(title, *ImageOps.contain(image, (1100, 750)).size)
        cv2.setMouseCallback(title, paint)
        while cv2.getWindowProperty(title, cv2.WND_PROP_VISIBLE) >= 1:
            if preview is None:
                frame = original.copy()
                frame[mask != 0] = (0, 0, 255)
            else:
                frame = cv2.cvtColor(np.asarray(preview), cv2.COLOR_RGBA2BGR)
            cv2.imshow(title, frame)
            key = cv2.waitKey(30) & 255
            if key == 27:
                break
            if key == ord('p') and mask.any() and not mask.all():
                preview = repair(image, mask) if preview is None else None
            if key == ord('s') and preview is not None:
                return preview
    finally:
        cv2.destroyAllWindows()
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('convert', 'resize', 'repair', 'sheet'):
        cmd = commands.add_parser(name)
        cmd.add_argument('inputs', type=Path, nargs='+' if name == 'sheet' else 1)
        cmd.add_argument('output', type=Path)
        if name == 'resize':
            cmd.add_argument('--size', nargs=2, type=int, required=True, metavar=('WIDTH', 'HEIGHT'))
        if name == 'repair':
            cmd.add_argument('--mask', type=Path)
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise FileExistsError(f'Output exists: {args.output}')
        if args.command == 'sheet':
            cols = min(4, len(args.inputs))
            image = Image.new('RGB', (cols * 256, ((len(args.inputs) + cols - 1) // cols) * 256), 'white')
            for i, path in enumerate(args.inputs):
                tile = ImageOps.pad(load(path), (256, 256))
                image.paste(tile, (i % cols * 256, i // cols * 256), tile)
        else:
            image = load(args.inputs[0])
            if args.command == 'resize':
                image = image.resize(tuple(args.size), Image.Resampling.LANCZOS)
            elif args.command == 'repair':
                if args.output.suffix.lower() != '.png':
                    raise ValueError('Repair requires lossless .png output')
                if args.mask:
                    import numpy as np
                    image = repair(image, np.asarray(load(args.mask).convert('L')))
                else:
                    image = brush(image)
                    if image is None:
                        return
        fmt = Image.registered_extensions().get(args.output.suffix.lower())
        if fmt == 'JPEG':
            image = image.convert('RGB')
        if fmt not in Image.SAVE:
            raise ValueError('Unsupported output image extension')
        with args.output.open('xb') as stream:
            image.save(stream, format=fmt)
    except (OSError, ValueError, ImportError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
