#!/usr/bin/env python3
from rule_sources import fetch_lines_from_url, read_sources, render

RULE_URLS = [
    "https://yfamilys.com/rule/Alibaba.list",
    "https://yfamilys.com/rule/BiliBili.list",
    "https://yfamilys.com/rule/ByteDance.list",
    "https://yfamilys.com/rule/DouYin.list",
    "https://yfamilys.com/rule/iQIYI.list",
    "https://yfamilys.com/rule/JingDong.list",
    "https://yfamilys.com/rule/MeiTuan.list",
    "https://yfamilys.com/rule/NetEase.list",
    "https://yfamilys.com/rule/NetEaseMusic.list",
    "https://yfamilys.com/rule/QQ.list",
    "https://yfamilys.com/rule/QQMusic.list",
    "https://yfamilys.com/rule/Tencent.list",
    "https://yfamilys.com/rule/TencentVideo.list",
    "https://yfamilys.com/rule/WeChat.list",
    "https://yfamilys.com/rule/XiaoHongShu.list",
    "https://yfamilys.com/rule/Youku.list",
    "https://yfamilys.com/rule/Apple.list",
    "https://yfamilys.com/rule/ChinaMedia.list",
    "https://yfamilys.com/rule/ChinaNoMedia.list",
    "https://yfamilys.com/rule/ChinaMaxNoMedia.list",
    "https://yfamilys.com/rule/China.list",
    "https://yfamilys.com/rule/ChinaIPs.list",
    "https://yfamilys.com/rule/ChinaIPsBGP.list",
    "https://yfamilys.com/rule/IPs-CN.list",
    "https://yfamilys.com/rule/ASN-CN.list"
]

OUTPUT_FILES = [
    "lists/china_max_sr.list"
]


def generate():
    sources = read_sources(RULE_URLS, fetch_lines_from_url)
    return render(sources, "whatshub.top", compact=True)


def main():
    from update_rules import update
    update("ChinaMax")


if __name__ == "__main__":
    main()
