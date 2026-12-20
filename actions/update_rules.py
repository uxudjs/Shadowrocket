"""Generate and check the entire batch in memory before replacing any files."""
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from check_rule_counts import (COUNTS, GENERATORS, SUFFIXES, approvals, count_rules,
                               load_counts, verify, verify_sources)


def update(only=None):
    approved = approvals()
    counts = load_counts(COUNTS.read_text(encoding="utf-8"))
    readme_path = Path("README.md")
    readme = readme_path.read_text(encoding="utf-8")
    outputs = {}
    for label, module in GENERATORS.items():
        if only is not None and only != label:
            continue
        content, sources = module.generate()
        verify_sources(label, counts[label], sources, approved)
        counts[label] = sources
        path = Path(module.OUTPUT_FILES[0])
        total = count_rules(content, ai=label == "AI")
        for suffix in SUFFIXES:
            prefix = f"{label}{suffix}**"
            readme = re.sub(re.escape(prefix) + r"[0-9]+\*\*", f"{prefix}{total}**", readme)
        verify(label, path.read_text(encoding="utf-8"), content, readme, approved)
        outputs[path] = content
        print(f"{label} merged rule count: {total}")

    outputs[readme_path] = readme
    outputs[COUNTS] = json.dumps(counts, indent=2, sort_keys=True) + "\n"
    with TemporaryDirectory(dir=".") as directory:
        for path, text in outputs.items():
            (Path(directory) / path.name).write_text(text, encoding="utf-8")
        for path in outputs:
            (Path(directory) / path.name).replace(path)


if __name__ == "__main__":
    try:
        update()
    except (ValueError, OSError) as exc:
        sys.exit(f"Rule update stopped before publication: {exc}")
