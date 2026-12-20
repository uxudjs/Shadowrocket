import unittest

from check_rule_counts import LISTS, count_rules, parse_approvals, verify
from fuck_ad_rule import DNS_EXCLUSIONS, keep_rule


def sample(n):
    return f"# Total rules: {n}\n\n# section\n" + "".join(
        f"DOMAIN,{i}.example.invalid\n" for i in range(n))


def readme(label, n):
    return (f"{label}合并规则总数：**{n}**\n{label}合併規則總數：**{n}**\n"
            f"{label} merged rule count: **{n}**")


class RuleUpdateTest(unittest.TestCase):
    def test_app_dns_exclusions_across_sources(self):
        self.assertTrue({
            "httpdns.bilivideo.com", "httpdns.music.163.com", "dns.jd.com",
            "dig.bdurl.net", "amdc.alipay.com", "doh.dns.apple.com",
        }.issubset(DNS_EXCLUSIONS))
        sources = [
            [f"DOMAIN-SUFFIX,{host}" for host in DNS_EXCLUSIONS],
            [f"domain, {host.upper()}.,REJECT" for host in DNS_EXCLUSIONS],
        ]
        self.assertFalse(any(keep_rule(rule) for source in sources for rule in source))

    def test_dns_exclusions_are_exact_and_domain_only(self):
        keep = ["DOMAIN,ad.dns.jd.com", "DOMAIN-SUFFIX,notdns.jd.com",
                "DOMAIN-SUFFIX,dns.jd.com.example", "DOMAIN-KEYWORD,dns.jd.com",
                "DOMAIN-SUFFIX,dns.ximalaya.com", "DOMAIN-SUFFIX,ad.weibo.cn"]
        self.assertTrue(all(keep_rule(rule) for rule in keep))

    def test_wechat_dns_exclusions(self):
        sources = [
            ["DOMAIN-SUFFIX,aedns.weixin.qq.com", "DOMAIN-SUFFIX,dns.weixin.qq.com",
             "DOMAIN-SUFFIX,ad.weixin.qq.com", "DOMAIN,other.dns.weixin.qq.com"],
            ["DOMAIN-SUFFIX,dns.weixin.qq.com", "DOMAIN-SUFFIX,dns.weixin.qq.com.cn",
             "DOMAIN, DNS.WeiXin.QQ.Com.,REJECT", "DOMAIN-SUFFIX,as.weixin.qq.com"],
        ]
        self.assertEqual(sorted(rule for source in sources for rule in source if keep_rule(rule)), [
            "DOMAIN,other.dns.weixin.qq.com",
            "DOMAIN-SUFFIX,ad.weixin.qq.com",
            "DOMAIN-SUFFIX,as.weixin.qq.com",
        ])

    def test_normal_updates(self):
        for label, _, _ in LISTS:
            for n in (81, 100, 125):
                with self.subTest(label=label, n=n):
                    self.assertEqual(verify(label, sample(100), sample(n), readme(label, n), {}), (100, n))

    def test_boundary_and_large_drop(self):
        for n in (80, 1):
            with self.assertRaisesRegex(ValueError, "drop"):
                verify("AI", sample(100), sample(n), readme("AI", n), {})

    def test_empty_malformed_or_miscounted(self):
        for content in ("", sample(0), "# Total rules: 1\nNot a rule", sample(1) * 2,
                        sample(1).replace("1", "2"), "DOMAIN,example.invalid"):
            with self.assertRaises(ValueError):
                count_rules(content)

    def test_approval_is_specific_and_cannot_bypass_content_checks(self):
        approved = parse_approvals("AI=20,FuckAd=35", "workflow_dispatch")
        self.assertEqual(verify("AI", sample(100), sample(20), readme("AI", 20), approved), (100, 20))
        for label, n in (("AI", 0), ("AI", 19), ("ChinaMax", 20)):
            with self.assertRaises(ValueError):
                verify(label, sample(100), sample(n), readme(label, n), approved)
        with self.assertRaisesRegex(ValueError, "README"):
            verify("AI", sample(100), sample(20), readme("AI", 20).replace("20", "30", 1), approved)

    def test_approval_requires_manual_run_and_valid_input(self):
        self.assertEqual(parse_approvals("", "schedule"), {})
        with self.assertRaises(ValueError):
            parse_approvals("AI=80", "schedule")
        for value in ("AI=0", "AI=-1", "AI=abc", "AI=80,AI=50", "Unknown=7"):
            with self.assertRaises(ValueError):
                parse_approvals(value, "workflow_dispatch")


if __name__ == "__main__":
    unittest.main()
