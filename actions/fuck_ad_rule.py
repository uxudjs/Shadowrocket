#!/usr/bin/env python3
from rule_sources import fetch_lines_from_url, read_sources, render

RULE_URLS = [
    "https://raw.githubusercontent.com/Cats-Team/AdRules/main/adrules.list",
    "https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/master/anti-ad-surge.txt"
]

OUTPUT_FILES = [
    "lists/fuck_ad_sr.list"
]

# Exclude only these DNS and routing hosts from upstream ad rules.
# Compare full names so that separate ad and tracking rules remain intact.
DNS_EXCLUSIONS = {
    "aedns.weixin.qq.com",
    "amdc.alipay.com",
    "amdcopen.m.taobao.com",
    "apidns.kwd.inkuai.com",
    "dig.bdurl.net",
    "dig.zjurl.cn",
    "dns.jd.com",
    "dns.qiyipic.iqiyi.com",
    "dns.weibo.cn",
    "dns.weixin.qq.com",
    "dns.weixin.qq.com.cn",
    "doh.dns.apple.com",
    "doh.iqiyi.com",
    "doh.ptqy.gitv.tv",
    "dotserver.douyucdn.cn",
    "hdns.ksyun.com",
    "httpdns-api.aliyuncs.com",
    "httpdns-browser.platform.dbankcloud.cn",
    "httpdns-sc.aliyuncs.com",
    "httpdns-sdk.n.netease.com",
    "httpdns.alicdn.com",
    "httpdns.baidu.com",
    "httpdns.baidubce.com",
    "httpdns.bcelive.com",
    "httpdns.bilivideo.com",
    "httpdns.browser.miui.com",
    "httpdns.c.cdnhwc2.com",
    "httpdns.cctv.com",
    "httpdns.danuoyi.tbcache.com",
    "httpdns.gslb.yy.com",
    "httpdns.huaweicloud.com",
    "httpdns.kg.qq.com",
    "httpdns.kwd.inkuai.com",
    "httpdns.meituan.com",
    "httpdns.music.163.com",
    "httpdns.n.netease.com",
    "httpdns.n.shifen.com",
    "httpdns.ocloud.heytapmobi.com",
    "httpdns.ocloud.oppomobile.com",
    "httpdns.platform.dbankcloud.cn",
    "httpdns.platform.dbankcloud.com",
    "httpdns.pro",
    "httpdns.push.oppomobile.com",
    "httpdns.volcengineapi.com",
    "httpdns.yunxindns.com",
    "httpdns.zybang.com",
    "httpdns1.cc.cdnhwc5.com",
    "httpsdns.baidu.com",
    "lofter.httpdns.c.163.com",
    "music.httpdns.c.163.com",
    "resolver.gslb.mi-idc.com",
}


# Browser phishing/malware protection is not advertising.
SAFETY_EXCLUSIONS = {
    "safebrowsing.googleapis.com",
    "safebrowsing.urlsec.qq.com",
}


def keep_rule(rule):
    fields = rule.split(",", 2)
    return not (fields[0].strip().upper() in {"DOMAIN", "DOMAIN-SUFFIX"}
                and fields[1].strip().lower().rstrip(".") in (DNS_EXCLUSIONS | SAFETY_EXCLUSIONS))


def generate():
    sources = read_sources(RULE_URLS, fetch_lines_from_url, keep=keep_rule)
    return render(sources, "adrules.top and anti-ad.net", compact=True)


def main():
    from update_rules import update
    update("FuckAd")


if __name__ == "__main__":
    main()
