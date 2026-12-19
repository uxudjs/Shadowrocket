"""Check the four generated lists as a single release before updating main."""
import os
import re
import subprocess
import sys
from pathlib import Path

# README label, output file, generator containing the source definitions.
LISTS = (
    ("AI", "lists/AI.list", "actions/ai_rule.py"),
    ("FuckAd", "lists/fuck_ad_sr.list", "actions/fuck_ad_rule.py"),
    ("ChinaMax", "lists/china_max_sr.list", "actions/china_max_rule.py"),
    ("GlobalProxy", "lists/global_proxy_sr.list", "actions/global_proxy_rule.py"),
)


def count_rules(content):
    header = None
    count = 0
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("# Total rules:"):
            match = re.fullmatch(r"# Total rules: ([0-9]+)", line)
            if not match or header is not None:
                raise ValueError("malformed or repeated count header")
            header = int(match[1])
        if line and not line.startswith("#"):
            if "," not in line:
                raise ValueError("unexpected non-rule line")
            count += 1
    if not count:
        raise ValueError("empty rule list")
    if header != count:
        raise ValueError(f"header says {header}, counted {count}")
    return count


def parse_approvals(raw, event):
    if not raw.strip():
        return {}
    if event != "workflow_dispatch":
        raise ValueError("only a manual run may approve a reduction")
    approved = {}
    for entry in raw.split(","):
        label, _, value = entry.strip().partition("=")
        if (label not in {item[0] for item in LISTS} or label in approved
                or not re.fullmatch(r"[1-9][0-9]{0,8}", value)):
            raise ValueError("use distinct list names and counts, e.g. AI=85,FuckAd=180000")
        approved[label] = int(value)
    return approved


def verify(label, previous, candidate, readme, approved):
    before = count_rules(previous)
    after = count_rules(candidate)
    for suffix in ("合并规则总数：", "合併規則總數：", " merged rule count: "):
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
        approved = parse_approvals(os.getenv("APPROVED_COUNTS", ""), os.getenv("GITHUB_EVENT_NAME"))
        readme = Path("README.md").read_text(encoding="utf-8")
    except (ValueError, OSError) as exc:
        sys.exit(f"Rule update stopped: {exc}")
    failed = False
    for label, path, generator in LISTS:
        try:
            old = git("show", f"origin/main:{path}")
            new = Path(path).read_text(encoding="utf-8")
            before, after = verify(label, old, new, readme, approved)
            modified = git("log", "-1", "--format=%cs", "--", generator).strip()
            print(f"{label}: {before} -> {after}. Sources in {generator} (changed {modified})")
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            print(f"::error file={generator}::{path} failed validation: {exc}", file=sys.stderr)
            failed = True
    if failed:
        sys.exit("No rule lists will be published.")


if __name__ == "__main__":
    main()
