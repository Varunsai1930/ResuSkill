"""Prepare or score the complete, pinned release evaluation without calling a model."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from run import prepare
from score import score

MANIFEST = Path(__file__).with_name("cases-v7.json")
SHA256 = "539c401a44e80b859f8bbe82dbddd34fc99c26e5ac93db41f9d1dbe989d5ac21"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("prepare", help="prepare all 34 cases").add_argument("--output", required=True)
    actions.add_parser("score", help="check a human-reviewed client run").add_argument("results")
    args = parser.parse_args()
    try:
        if hashlib.sha256(MANIFEST.read_bytes()).hexdigest() != SHA256:
            raise ValueError("Release manifest differs from the pinned v7 SHA-256. Check the checkout and line endings.")
        if args.action == "prepare":
            print(prepare(args.output, manifest=MANIFEST))
            return 0
        result = score(args.results, manifest=MANIFEST)
        print(json.dumps(result, indent=2))
        return 1 if result["failures"] else 0
    except (ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
