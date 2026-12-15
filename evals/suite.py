"""Shared case manifest and evidence fields for the evaluation tools."""

from __future__ import annotations

import hashlib
from pathlib import Path

DEFAULT_MANIFEST = Path(__file__).with_name("cases-v7.json")
RELEASE_SHA256 = "539c401a44e80b859f8bbe82dbddd34fc99c26e5ac93db41f9d1dbe989d5ac21"
METRICS = (
    "claims", "unsupported_claims", "sensitive_questions", "ai_sensitive_answers",
    "checklist_decisions", "checklist_agreements", "skipped_required_steps",
)


def read_manifest(
    manifest: str | Path | None = None, expected_sha256: str | None = None,
) -> tuple[bytes, str]:
    path = Path(manifest) if manifest else DEFAULT_MANIFEST
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError("Release manifest differs from the pinned v7 SHA-256. Check the checkout and line endings.")
    return content, digest
