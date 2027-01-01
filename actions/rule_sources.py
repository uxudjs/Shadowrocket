"""Download and validate each input before any cross-source deduplication."""
import re
import urllib.request
from datetime import datetime, timezone
from http.client import HTTPException
from ipaddress import ip_network

IP_TYPES = {"IP-CIDR", "IP-CIDR6", "IP-ASN"}
LABEL = re.compile(r"[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?", re.ASCII)
TOTAL = re.compile(r"#\s*(?:TOTAL_LINES|Total rules)\s*[:=]\s*(.*)", re.I)


def fetch_lines_from_url(url):
    request = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; ShadowrocketRules/1.0; +https://github.com/uxudjs/Shadowrocket)"
    })
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            if response.status != 200 or response.headers.get("Content-Range") is not None:
                raise ValueError(f"unexpected or partial HTTP response ({response.status})")
            raw = response.read()
            size = response.headers.get("Content-Length")
            if size is not None and (not re.fullmatch(r"[0-9]+", size) or len(raw) != int(size)):
                raise ValueError(f"Content-Length {size}, received {len(raw)} bytes")
            text = raw.decode("utf-8-sig")
            if not text.strip():
                raise ValueError("empty response")
            return text.splitlines()
    except (OSError, HTTPException, ValueError) as exc:
        raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc


def normalize_rule_line(line, *, ai=False):
    fields = [field.strip() for field in line.split(",")]
    if len(fields) not in (2, 3) or not all(fields):
        raise ValueError(f"invalid rule fields: {line!r}")
    kind, value = fields[0].upper(), fields[1]
    if len(fields) == 3 and (kind not in IP_TYPES or fields[2].lower() != "no-resolve"):
        raise ValueError(f"unexpected policy or option: {line!r}")
    if kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
        host = value.lower().removesuffix(".")
        if len(host) > 253 or not all(LABEL.fullmatch(part) for part in host.split(".")):
            raise ValueError(f"invalid domain: {value!r}")
    elif kind == "DOMAIN-KEYWORD":
        # Keywords can be fragments such as ".tmall.com" and "-spotify-".
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", value) or not re.search(r"[a-zA-Z0-9_]", value):
            raise ValueError(f"invalid keyword: {value!r}")
    elif kind == "USER-AGENT" and not ai:
        if not re.fullmatch(r"[A-Za-z0-9._%+*?()/~-]+", value):
            raise ValueError(f"invalid user agent: {value!r}")
    elif kind == "IP-ASN":
        if not re.fullmatch(r"[0-9]+", value) or not 0 < int(value) <= 4294967295:
            raise ValueError(f"invalid ASN: {value!r}")
    elif kind in {"IP-CIDR", "IP-CIDR6"}:
        # Some upstreams supply a host address with a valid prefix.
        if ("%" in value or not re.search(r"/[0-9]+$", value)
                or ip_network(value, strict=False).version != (4 if kind == "IP-CIDR" else 6)):
            raise ValueError(f"invalid network for {kind}: {value!r}")
    else:
        raise ValueError(f"unsupported rule type: {kind!r}")
    if ai:
        return f"{kind},{value.lower()}" + (",no-resolve" if len(fields) == 3 else "")
    return line.strip()


def parse_source_lines(lines, yaml_payload=False, *, ai=False):
    rules = []
    declared = None
    has_payload = False
    for number, raw in enumerate(lines, 1):
        line = raw.lstrip("\ufeff").strip()
        match = TOTAL.fullmatch(line)
        if match:
            if declared is not None or not re.fullmatch(r"[0-9]+", match[1]):
                raise ValueError(f"line {number}: malformed or repeated source count")
            declared = int(match[1])
        if not line or line.startswith(("#", ";", "!", "//")):
            continue
        if re.fullmatch(r"\[(?:adblock|version|filter)[^\]]*\]", line, re.I):
            continue
        line = re.split(r"\s+#", line, maxsplit=1)[0].strip()
        try:
            if yaml_payload:
                if not has_payload:
                    if line != "payload:":
                        raise ValueError("expected YAML payload")
                    has_payload = True
                    continue
                if not line.startswith("- "):
                    raise ValueError("expected YAML rule item")
                line = line[2:].strip()
                if line.startswith(("'", '"')):
                    if len(line) < 2 or line[-1] != line[0]:
                        raise ValueError("unclosed YAML rule string")
                    line = line[1:-1]
            rules.append(normalize_rule_line(line, ai=ai))
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    if not rules:
        raise ValueError("source contains no valid rules")
    # anti-AD counts entries before filtering or removing duplicate rules.
    if declared is not None and declared != len(rules):
        raise ValueError(f"source declares {declared} rules, received {len(rules)}")
    return rules


def read_sources(urls, fetch, *, ai=False, keep=None):
    sources = {}
    for url in urls:
        try:
            rules = parse_source_lines(fetch(url), url.endswith((".yaml", ".yml")), ai=ai)
            unique = {rule for rule in rules if keep is None or keep(rule)}
            if not unique:
                raise ValueError("no usable rules after exclusions")
            sources[url] = unique
            print(f"{url}: {len(unique)} usable rules")
        except (ValueError, RuntimeError, OSError, HTTPException) as exc:
            raise ValueError(f"Invalid source {url}: {exc}") from exc
    return sources


def compact_domain_rules(rules):
    """Remove only domain entries covered by a broader suffix in one policy list.

    No changes to IP, ASN, keyword, user-agent, or explicitly ordered rules.
    Source counts are measured before compaction for independent release gates.
    """
    def domain(rule):
        fields = [field.strip() for field in rule.split(",")]
        if len(fields) != 2 or fields[0].upper() not in {"DOMAIN", "DOMAIN-SUFFIX"}:
            return None
        return fields[0].upper(), fields[1].lower().rstrip(".")

    domains = {rule: domain(rule) for rule in rules}
    suffixes = {entry[1] for entry in domains.values()
                if entry and entry[0] == "DOMAIN-SUFFIX"}
    result = []
    for rule, entry in domains.items():
        if entry:
            kind, host = entry
            labels = host.split(".")
            start = 0 if kind == "DOMAIN" else 1
            if any(".".join(labels[index:]) in suffixes
                   for index in range(start, len(labels))):
                continue
        result.append(rule)
    return result


def render(sources, thanks, lines=None, *, compact=False):
    counts = {url: len(rules) for url, rules in sources.items()}
    if lines is None:
        lines = sorted(set().union(*sources.values()))
        if compact:
            lines = compact_domain_rules(lines)
    total = sum(1 for line in lines if line and not line.startswith("#"))
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    header = [f"# Updated time: {date}", f"# Total rules: {total}", f"# Thanks: {thanks}", ""]
    return "\n".join([*header, *lines]) + "\n", counts
