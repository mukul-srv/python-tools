"""Convert a UTF-8 syllabus with one topic per line to a Markdown checklist."""
import argparse
import re
from pathlib import Path


def checklist(text):
    for line in text.splitlines():
        topic = re.sub(r'^(?:[-*•]|\d+[.)])\s+', '', line.strip())
        if topic:
            yield topic if topic.startswith('#') else f'- [ ] {topic}'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('syllabus', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        lines = list(checklist(args.syllabus.read_text(encoding='utf-8-sig')))
        if not lines:
            parser.error('No topics found')
        with args.output.open('x', encoding='utf-8') as out:
            out.write('\n'.join(lines) + '\n')
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
