#!/usr/bin/env python
"""Refresh the bundled glossary from carpentries/glosario.

USAGE:
    python utils/download_data.py [--url URL] [--output PATH]

Downloads glossary.yml, checks that it parses as a non-empty YAML list of
entries that each carry a ``slug``, and only then replaces the bundled copy.
The replacement is atomic, and nothing is written when the content is
unchanged, so the script is safe to run repeatedly.
"""

import argparse
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

import yaml

DEFAULT_URL = (
    "https://raw.githubusercontent.com/carpentries/glosario/main/glossary.yml"
)
DEFAULT_OUTPUT = (
    Path(__file__).resolve().parent.parent / "glosario" / "data" / "glossary.yml"
)


def validate(content):
    """Return the number of entries, raising ValueError if content is unusable."""
    try:
        data = yaml.safe_load(content.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as err:
        raise ValueError(f"download is not valid UTF-8 YAML: {err}") from err
    if not isinstance(data, list) or not data:
        raise ValueError("download is not a non-empty YAML list")
    for index, entry in enumerate(data):
        if not isinstance(entry, dict) or not entry.get("slug"):
            raise ValueError(f"entry {index} has no slug")
    return len(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    if not args.url.startswith("https://"):
        print("error: --url must be an https:// URL", file=sys.stderr)
        return 1

    try:
        with urllib.request.urlopen(args.url, timeout=60) as response:
            content = response.read()
        count = validate(content)
    except (OSError, ValueError) as err:
        print(f"error: {err}; keeping existing {args.output}", file=sys.stderr)
        return 1

    if args.output.exists() and args.output.read_bytes() == content:
        print(f"{args.output} already up to date ({count} terms)")
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=args.output.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(content)
        os.replace(tmp_name, args.output)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    print(f"wrote {args.output} ({count} terms)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
