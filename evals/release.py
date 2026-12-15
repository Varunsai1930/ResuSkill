"""Prepare or score the complete, pinned release evaluation without calling a model."""

import argparse
import json
import subprocess
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from .run import prepare
    from .score import score
    from .suite import RELEASE_SHA256
else:
    from run import prepare
    from score import score
    from suite import RELEASE_SHA256


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("prepare", help="prepare all 34 cases").add_argument("--output", required=True)
    actions.add_parser("score", help="check a human-reviewed client run").add_argument("results")
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            print(prepare(args.output, expected_sha256=RELEASE_SHA256))
            return 0
        result = score(args.results, expected_sha256=RELEASE_SHA256)
        print(json.dumps(result, indent=2))
        return 1 if result["failures"] else 0
    except (ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
