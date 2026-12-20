#!/usr/bin/env python3
from typing import Iterable, List, Set, Tuple

from rule_sources import fetch_lines_from_url, parse_source_lines, read_sources, render

# > Dola（豆包海外版）：只维护这里，生成的规则始终置顶。
DOLA_RULES = [
    "DOMAIN-SUFFIX,dola.com",
    "DOMAIN-SUFFIX,ciciai.com",
    "DOMAIN-SUFFIX,ibyteimg.com",
    "DOMAIN-SUFFIX,byteintlapi.com",
]

RULE_SOURCES = [
    ("AI", "https://ddgksf2013.top/filter/Ai.yaml"),
    (
        "Apple Intelligence",
        "https://raw.githubusercontent.com/ddgksf2013/Filter/refs/heads/master/AppleIntelligence.list",
    ),
]

OUTPUT_FILES = ["lists/AI.list"]
RULE_URLS = [url for _, url in RULE_SOURCES]


def merge_and_deduplicate_rules(
    source_rules: List[Tuple[str, Iterable[str]]],
) -> List[Tuple[str, List[str]]]:
    unique_rules: Set[str] = set()
    merged_sources: List[Tuple[str, List[str]]] = []
    for index, (name, rules) in enumerate(source_rules):
        merged_rules: List[str] = []
        for rule in rules:
            if rule not in unique_rules:
                unique_rules.add(rule)
                merged_rules.append(rule)
        # Dola 保留手动顺序；上游各自排序，跨来源只去除完全相同的规则。
        if index > 0:
            merged_rules.sort()
        merged_sources.append((name, merged_rules))
    return merged_sources


def generate():
    local = parse_source_lines(DOLA_RULES, ai=True)
    sources = read_sources(RULE_URLS, fetch_lines_from_url, ai=True)
    sections = [("Dola", local)] + [(name, sources[url]) for name, url in RULE_SOURCES]
    lines = []
    for name, rules in merge_and_deduplicate_rules(sections):
        if rules:
            lines.extend([f"# > {name}", *rules, ""])
    return render(sources, "ddgksf2013 and uxudjs", lines[:-1])


def main():
    from update_rules import update
    update("AI")


if __name__ == "__main__":
    main()
