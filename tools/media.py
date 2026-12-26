"""Trim, resize and normalize local media with FFmpeg."""

import argparse
import math
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--start', type=float, default=0, help='Start in seconds')
    parser.add_argument('--duration', type=float, help='Length in seconds')
    parser.add_argument('--width', type=int, help='Video width, preserving aspect ratio')
    parser.add_argument('--normalize', action='store_true', help='Normalize audio to -16 LUFS')
    args = parser.parse_args()
    if not args.source.is_file() or args.output.exists():
        parser.error('Expected a local input file and a new output path')
    if args.output.suffix.lower() not in {'.mp4', '.mov', '.mkv', '.webm', '.mp3', '.wav', '.flac', '.m4a', '.ogg'}:
        parser.error('Use a single audio or video file format (see docs/media.md)')
    if not math.isfinite(args.start) or args.start < 0:
        parser.error('Start must be nonnegative')
    command = ['ffmpeg', '-nostdin', '-v', 'error', '-n', '-ss', str(args.start), '-i', str(args.source.absolute())]
    if args.duration is not None:
        if not math.isfinite(args.duration) or args.duration <= 0:
            parser.error('Duration must be positive')
        command.extend(['-t', str(args.duration)])
    if args.width is not None:
        if args.width <= 0 or args.width % 2:
            parser.error('Width must be a positive even number')
        command.extend(['-vf', f'scale={args.width}:-2'])
    if args.normalize:
        command.extend(['-af', 'loudnorm=I=-16:TP=-1.5:LRA=11'])
    try:
        subprocess.run([*command, str(args.output.absolute())], check=True)
    except OSError as error:
        parser.error(f'Cannot run FFmpeg: {error}')
    except subprocess.CalledProcessError:
        parser.error('FFmpeg failed; check the input, output format and filters')


if __name__ == '__main__':
    main()
