"""Generate three fictional application drafts for visual release checks."""

import argparse
import json
import os
import sys
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/resuskill/scripts"))

from resuskill_core import jobs, package, profile, render  # noqa: E402
from resuskill_core.util import ResuError  # noqa: E402

PRIVATE_NOTE = "Private review question: what salary do you expect?"


def fixture(name):
    text = (ROOT / "tests/fixtures" / name).read_text(encoding="utf-8")
    return json.loads(text) if name.endswith(".json") else text


def example(kind):
    facts = fixture("profile.json")
    resume = fixture("proposal_good.json")
    resume["education"] = ["edu-1"]
    if kind == "multilingual":
        facts["contact"].update(name="Zoë García 山田", location="Montréal, Québec")
        facts["education"][0]["institution"] = "Université Exemple · 東京大学校"
        facts["experience"][0]["organization"] = "Données & Analyse 東京"
        facts["projects"][0]["name"] = "Aufgabenübersicht · परियोजना"
    elif kind == "long":
        facts["contact"]["links"]["portfolio"] = "https://example.com/" + "portfolio" * 12
        original = facts["experience"][0]
        facts["experience"] = []
        resume["experience"] = []
        for index, team in enumerate(("Reports", "Billing", "Payments", "Delivery", "Operations",
                                      "Research", "Customer Support", "Inventory", "Analytics", "Planning"), 1):
            entry = deepcopy(original)
            entry.update(organization=f"Example {team}", start=str(2026 - index), end=str(2027 - index))
            facts["experience"].append(entry)
            resume["experience"].append({
                "entry": f"exp-{index}",
                "bullets": [{"text": text, "sources": [f"exp-{index}-b{n}"]}
                            for n, text in enumerate(entry["bullets"], 1)],
            })
    return facts, resume


def generate(output, pdf=False):
    output.mkdir(parents=True, exist_ok=False)
    results = {}
    for kind in ("short", "long", "multilingual"):
        with patch.dict(os.environ, RESUSKILL_HOME=str(output / kind)):
            facts, resume = example(kind)
            profile.save(facts)
            job = jobs.add("Example Company", "Backend Engineer", fixture("job.txt"))["id"]
            jobs.set_requirements(job, fixture("requirements.json"))
            package.propose_resume(job, resume)
            package.accept_resume(job)
            package.add_question(job, PRIVATE_NOTE, False, None, "chars", None)
            files = render.render(job, want_pdf=pdf)
            review = Path(files["review"]).read_text(encoding="utf-8")
            html = Path(files["resume"]).read_text(encoding="utf-8")
            if PRIVATE_NOTE not in review or PRIVATE_NOTE in html or facts["contact"]["name"] not in html:
                raise ValueError(f"{kind}: check review privacy and resume identity")
            results[kind] = files
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new private directory")
    parser.add_argument("--pdf", action="store_true", help="also print with your Chromium-based browser")
    args = parser.parse_args()
    try:
        print(json.dumps(generate(args.output.expanduser().resolve(), args.pdf), indent=2))
    except (ResuError, OSError, ValueError) as exc:
        parser.exit(1, f"error: {exc}\n")
