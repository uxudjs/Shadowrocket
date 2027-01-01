#!/usr/bin/env python3
from rule_sources import fetch_lines_from_url, read_sources, render

RULE_URLS = [
    "https://yfamilys.com/rule/GitHub.list",
    "https://yfamilys.com/rule/Speedtest.list",
    "https://yfamilys.com/rule/Telegram.list",
    "https://yfamilys.com/rule/ProxyMedia.list",
    "https://yfamilys.com/rule/GlobalMedia.list",
    "https://yfamilys.com/rule/Proxy.list",
    "https://yfamilys.com/rule/Global.list"
]

OUTPUT_FILES = [
    "lists/global_proxy_sr.list"
]


def generate():
    sources = read_sources(RULE_URLS, fetch_lines_from_url)
    return render(sources, "yfamilys.com", compact=True)


def main():
    from update_rules import update
    update("GlobalProxy")


if __name__ == "__main__":
    main()
