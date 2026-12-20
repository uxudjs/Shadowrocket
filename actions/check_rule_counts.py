"""Check the generated release against main again after every rebase."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import ai_rule
import china_max_rule
import fuck_ad_rule
import global_proxy_rule
from rule_sources import normalize_rule_line

GENERATORS = {
    "AI": ai_rule,
    "FuckAd": fuck_ad_rule,
    "ChinaMax": china_max_rule,
    "GlobalProxy": global_proxy_rule,
}
LISTS = tuple((label, module.OUTPUT_FILES[0], f"actions/{module.__name__}.py")
              for label, module in GENERATORS.items())
COUNTS = Path("actions/source_counts.json")
SUFFIXES = ("合并规则总数：", "合併規則總數：", " merged rule count: ")


def count_rules(content, *, ai=False):
    header = None
    seen = set()
    for number, line in enumerate(content.splitlines(), 1):
        line = line.strip()
        if line.startswith("# Total rules:"):
            match = re.fullmatch(r"# Total rules: ([0-9]+)", line)
            if not match or header is not None:
                raise ValueError("malformed or repeated count header")
            header = int(match[1])
        if line and not line.startswith("#"):
            try:
                rule = normalize_rule_line(line, ai=ai)
            except ValueError as exc:
                raise ValueError(f"line {number}: {exc}") from exc
            if rule in seen:
                raise ValueError(f"line {number}: duplicate rule")
            seen.add(rule)
    if not seen:
        raise ValueError("empty rule list")
    if header != len(seen):
        raise ValueError(f"header says {header}, counted {len(seen)}")
    return len(seen)


def source_key(label, url):
    return f"{label}/{url.rsplit('/', 1)[1]}"


def load_counts(content):
    data = json.loads(content)
    if not isinstance(data, dict) or data.keys() != GENERATORS.keys():
        raise ValueError("incomplete source count manifest")
    for label, module in GENERATORS.items():
        counts = data[label]
        urls = module.RULE_URLS
        if (not isinstance(counts, dict) or not urls or counts.keys() != set(urls)
                or len({source_key(label, url) for url in urls}) != len(urls)):
            raise ValueError(f"{label}: missing, unexpected or ambiguous sources")
        for url, count in counts.items():
            if type(count) is not int or count < 1:
                raise ValueError(f"{label}: invalid source count for {url}")
    return data


def parse_approvals(raw, event):
    if not raw.strip():
        return {}
    if event != "workflow_dispatch":
        raise ValueError("only a manual run may approve a reduction")
    keys = set(GENERATORS) | {source_key(label, url) for label, module in GENERATORS.items()
                              for url in module.RULE_URLS}
    approved = {}
    for entry in raw.split(","):
        key, _, value = entry.strip().partition("=")
        if key not in keys or key in approved or not re.fullmatch(r"[1-9][0-9]{0,8}", value):
            raise ValueError("use distinct names and counts, e.g. AI=85,ChinaMax/Alibaba.list=1200")
        approved[key] = int(value)
    return approved


def approvals():
    return parse_approvals(os.getenv("APPROVED_COUNTS", ""), os.getenv("GITHUB_EVENT_NAME"))


def verify_sources(label, previous, candidate, approved):
    if candidate.keys() != previous.keys() or not candidate:
        raise ValueError(f"{label}: source set changed")
    for url, before in previous.items():
        key = source_key(label, url)
        after = candidate[url]
        if type(after) is not int or after < 1:
            raise ValueError(f"{label}: empty or invalid source {url}")
        if key in approved and approved[key] != after:
            raise ValueError(f"{key}: reviewed count differs from current count {after}")
        # Use distinct usable rules, not the marginal contribution to the union.
        # A single edit on a small feed (some have only two rules) is normal.
        if before - after >= 2 and after * 100 <= before * 90 and key not in approved:
            raise ValueError(f"{url}: {before} -> {after} (source drop >= 10%). "
                             f"Check for truncation before approving {key}={after} in a manual run")


def verify(label, previous, candidate, readme, approved):
    before = count_rules(previous, ai=label == "AI")
    after = count_rules(candidate, ai=label == "AI")
    for suffix in SUFFIXES:
        prefix = f"{label}{suffix}**"
        if readme.count(prefix) != 1 or f"{prefix}{after}**" not in readme:
            raise ValueError(f"README does not match {after} generated rules")
    if label in approved and approved[label] != after:
        raise ValueError(f"reviewed count differs from current count {after}")
    if after * 100 <= before * 80 and label not in approved:
        raise ValueError(f"{before} -> {after} (drop >= 20%). Check sources before "
                         f"approving {label}={after} in a manual run")
    return before, after


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8")


def main():
    try:
        approved = approvals()
        readme = Path("README.md").read_text(encoding="utf-8")
        prior = load_counts(git("show", f"origin/main:{COUNTS}"))
        current = load_counts(COUNTS.read_text(encoding="utf-8"))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Rule update stopped: {exc}")
    failed = False
    for label, path, generator in LISTS:
        try:
            verify_sources(label, prior[label], current[label], approved)
            old = git("show", f"origin/main:{path}")
            new = Path(path).read_text(encoding="utf-8")
            before, after = verify(label, old, new, readme, approved)
            print(f"{label}: {before} -> {after}, {len(current[label])} sources checked")
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            print(f"::error file={generator}::{path} failed validation: {exc}", file=sys.stderr)
            failed = True
    if failed:
        sys.exit("No rule lists will be published.")


if __name__ == "__main__":
    main()
