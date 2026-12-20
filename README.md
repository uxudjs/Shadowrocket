# Shadowrocket

[![Update all rules](https://github.com/uxudjs/Shadowrocket/actions/workflows/update_rules.yml/badge.svg)](https://github.com/uxudjs/Shadowrocket/actions/workflows/update_rules.yml)

### 🌐 选择语言 | 選擇語言 | Choose Language

- [🇨🇳 简体中文](#-简体中文)
- [🇹🇼 繁體中文](#-繁體中文)
- [🇺🇸 English](#-english)

---

## 🇨🇳 简体中文

Shadowrocket 配置、规则集与模块合集，提供出国、回国、去广告、中国直连和全球代理等常用方案。

### 主要功能

- 🚀 **四套配置** - 按需选择默认代理、按名单代理、回国影音或家庭内网访问。
- 🛡️ **去广告规则** - 聚合多个上游规则源，自动过滤、去重并排序
- 🇨🇳 **中国直连规则** - 聚合常用中国大陆服务、媒体、IP 与 ASN 规则
- 🌍 **全球代理规则** - 覆盖 GitHub、Telegram、流媒体及其他常用境外服务
- 🤖 **AI 聚合规则** - 合并自维护 Dola、通用 AI 和 Apple Intelligence 规则
- 🧩 **实用模块合集** - 提供应用去广告、功能增强与 Apple 系统追踪屏蔽模块
- 🔄 **每日自动更新** - GitHub Actions 自动更新规则文件及 README 中的规则数量
- 📱 **直接订阅使用** - 配置、规则集和模块均可通过 Raw 链接导入 Shadowrocket

### 配置文件

| 使用场景 | 说明 | 配置链接 |
|:---:|---|:---:|
| **出国规则** | 中国大陆服务直连，其余流量按规则代理 | [Across_GFW.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Across_GFW.conf) |
| **按名单代理** | 中国大陆服务直连，全球代理名单走代理，未匹配流量直连 | [Across_GFW_Global.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Across_GFW_Global.conf) |
| **回国规则** | 中国大陆媒体服务走代理，其余流量默认直连 | [Back_CN.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Back_CN.conf) |
| **家庭内网** | 通过代理访问家庭内网，其余流量直连 | [Go_Home.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Go_Home.conf) |

两份 Across 配置的 AI 规则使用 `RES`。请先配置同名节点或策略组，或替换为已有策略。公开版默认关闭 MITM，不含证书和密码。

请为 `Go_Home` 选择能访问家庭内网的节点。`192.168.0.0/16` 和 `home.arpa`、`lan`、`intranet` 域名走代理。若与本地网段重叠，请先调整路由。

### 规则订阅

| 规则名称 | 当前数量 | 说明 | 订阅链接 |
|:---:|:---:|---|:---:|
| **AI** | AI合并规则总数：**116** | Dola、通用 AI 与 Apple Intelligence 规则集 | [订阅](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/AI.list) |
| **FuckAD** | FuckAd合并规则总数：**244693** | 去广告规则集 | [订阅](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/fuck_ad_sr.list) |
| **ChinaMax** | ChinaMax合并规则总数：**52330** | 中国大陆直连规则集 | [订阅](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/china_max_sr.list) |
| **GlobalProxy** | GlobalProxy合并规则总数：**52176** | 全球代理规则集 | [订阅](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/global_proxy_sr.list) |

### 模块下载

| 模块名称 | 说明 | 下载链接 |
|:---:|---|:---:|
| **FuckAppsAD** | 净化墨迹天气、彩云天气、中国联通、微信、夸克、12306、闲鱼、高德地图等应用广告 | [下载](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/fuck_apps_ad_sr.sgmodule) |
| **FuckAppsVIP** | 集成 Endel、AdGuard、扫描全能王、有道词典、百度云、地震预警 ICL、波点音乐、句读、彩云天气（≤ 7.20.2）等脚本 | [下载](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/fuck_apps_vip_sr.sgmodule) |
| **AppleSystemBlock** | 屏蔽部分 Apple 系统追踪与安全浏览遥测域名 | [下载](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/apple_block_sr.sgmodule) |

### 安装使用

#### 1. 导入配置文件

1. 复制所需配置链接
2. 打开 Shadowrocket，进入「配置」
3. 点击右上角「+」，粘贴链接并下载
4. 选中配置文件后按实际节点情况调整策略

#### 2. 添加规则订阅

1. 打开「配置」→「规则集」
2. 点击右上角「+」
3. 粘贴规则订阅链接并下载

#### 3. 添加模块

1. 打开首页「模块」
2. 点击右上角「+」
3. 粘贴模块链接并下载
4. 启用含脚本或重写功能的模块前，请确认已正确配置并信任 MITM 证书

### 自动更新

- 统一规则工作流每天 **19:00 UTC** 运行，也支持在 Actions 页面手动触发
- 推送到 `main` 时，只有同时修改 `actions/*.py` 并在提交消息中包含 `[update-rules]` 才会执行更新。自动生成的列表不会触发下一轮。
- 先逐一校验来源，再合并去重。传输不完整、规则格式错误、声明数量不符或过滤后没有有效规则时，整批停止。
- 四类规则与 README 计数在同一任务中更新，并通过一次提交统一推送
- Dola 自维护规则位于 `actions/ai_rule.py` 顶部的 `DOLA_RULES`；生成的 `lists/AI.list` 优先列出 Dola，再聚合两个上游来源
- AI 规则更新时间沿用 `# Updated time: YYYY-MM-DD` 格式（UTC 日期），订阅地址保持不变
- 并发锁确保同一时间只有一个更新任务运行；重复触发可安全合并等待
- `actions/source_counts.json` 记录各来源过滤后、跨来源去重前的独立规则数。单个来源至少减少 2 条且降幅达到 10%，或合并列表降幅达到 20%，将暂停发布。发布前重新对照最新 `main`，并核对文件头及三种语言的 README 数量。
- 确认是正常缩减后，在 Actions → Update all rules 选择 `main` 手动运行，按日志填写 `approved_counts`（如 `ChinaMax/Alibaba.list=1200,AI=85`）。来源和合并列表分别核准，仅限准确数量，不能跳过内容检查。
- README 中的计数文本与规则脚本存在固定匹配关系，请勿随意修改计数标签

> 说明：本仓库不额外提供 DNS 泄漏优化，实际 DNS 行为取决于 Shadowrocket、系统及网络环境。模块可能依赖第三方脚本，使用前请自行评估兼容性与风险。

### 规则来源鸣谢

- 去广告规则：[Cats-Team/AdRules](https://github.com/Cats-Team/AdRules) · [privacy-protection-tools/anti-AD](https://github.com/privacy-protection-tools/anti-AD)
- 中国直连规则：[whatshub.top](https://whatshub.top/) · [yfamilys.com](https://yfamilys.com/)
- 全球代理规则：[yfamilys.com](https://yfamilys.com/)
- AI 规则：[ddgksf2013 Ai.yaml](https://ddgksf2013.top/filter/Ai.yaml) · [ddgksf2013 AppleIntelligence.list](https://raw.githubusercontent.com/ddgksf2013/Filter/refs/heads/master/AppleIntelligence.list) · Dola 自维护规则

---

## 🇹🇼 繁體中文

Shadowrocket 配置、規則集與模組合集，提供出國、回國、去廣告、中國直連和全球代理等常用方案。

### 主要功能

- 🚀 **四套設定** - 可選擇預設代理、按清單代理、回國影音或家庭內網存取。
- 🛡️ **去廣告規則** - 聚合多個上游規則來源，自動過濾、去重並排序
- 🇨🇳 **中國直連規則** - 聚合常用中國大陸服務、媒體、IP 與 ASN 規則
- 🌍 **全球代理規則** - 涵蓋 GitHub、Telegram、串流媒體及其他常用境外服務
- 🤖 **AI 聚合規則** - 合併自行維護的 Dola、通用 AI 與 Apple Intelligence 規則
- 🧩 **實用模組合集** - 提供應用程式去廣告、功能增強與 Apple 系統追蹤封鎖模組
- 🔄 **每日自動更新** - GitHub Actions 自動更新規則檔案及 README 中的規則數量
- 📱 **直接訂閱使用** - 配置、規則集和模組均可透過 Raw 連結匯入 Shadowrocket

### 配置檔案

| 使用情境 | 說明 | 配置連結 |
|:---:|---|:---:|
| **出國規則** | 中國大陸服務直連，其餘流量按規則代理 | [Across_GFW.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Across_GFW.conf) |
| **按清單代理** | 中國大陸服務直連，全球代理清單走代理，未命中時直連 | [Across_GFW_Global.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Across_GFW_Global.conf) |
| **回國規則** | 中國大陸媒體服務走代理，其餘流量預設直連 | [Back_CN.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Back_CN.conf) |
| **家庭內網** | 透過代理存取家庭內網，其餘流量直連 | [Go_Home.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Go_Home.conf) |

兩份 Across 設定的 AI 規則使用 `RES`。請先設定同名節點或策略群組，或替換成現有策略。公開版預設關閉 MITM，不含憑證和密碼。

請為 `Go_Home` 選擇能存取家庭內網的節點。`192.168.0.0/16` 和 `home.arpa`、`lan`、`intranet` 網域走代理。若與本地網段重疊，請先調整路由。

### 規則訂閱

| 規則名稱 | 目前數量 | 說明 | 訂閱連結 |
|:---:|:---:|---|:---:|
| **AI** | AI合併規則總數：**116** | Dola、通用 AI 與 Apple Intelligence 規則集 | [訂閱](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/AI.list) |
| **FuckAD** | FuckAd合併規則總數：**244693** | 去廣告規則集 | [訂閱](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/fuck_ad_sr.list) |
| **ChinaMax** | ChinaMax合併規則總數：**52330** | 中國大陸直連規則集 | [訂閱](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/china_max_sr.list) |
| **GlobalProxy** | GlobalProxy合併規則總數：**52176** | 全球代理規則集 | [訂閱](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/global_proxy_sr.list) |

### 模組下載

| 模組名稱 | 說明 | 下載連結 |
|:---:|---|:---:|
| **FuckAppsAD** | 淨化墨跡天氣、彩雲天氣、中國聯通、微信、夸克、12306、閒魚、高德地圖等應用程式廣告 | [下載](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/fuck_apps_ad_sr.sgmodule) |
| **FuckAppsVIP** | 整合 Endel、AdGuard、掃描全能王、有道詞典、百度雲、地震預警 ICL、波點音樂、句讀、彩雲天氣（≤ 7.20.2）等腳本 | [下載](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/fuck_apps_vip_sr.sgmodule) |
| **AppleSystemBlock** | 封鎖部分 Apple 系統追蹤與安全瀏覽遙測網域 | [下載](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/apple_block_sr.sgmodule) |

### 安裝使用

#### 1. 匯入配置檔案

1. 複製所需配置連結
2. 開啟 Shadowrocket，進入「配置」
3. 點選右上角「+」，貼上連結並下載
4. 選取配置檔案後按實際節點情況調整策略

#### 2. 新增規則訂閱

1. 開啟「配置」→「規則集」
2. 點選右上角「+」
3. 貼上規則訂閱連結並下載

#### 3. 新增模組

1. 開啟首頁「模組」
2. 點選右上角「+」
3. 貼上模組連結並下載
4. 啟用含腳本或重寫功能的模組前，請確認已正確配置並信任 MITM 憑證

### 自動更新

- 統一規則工作流程每天 **19:00 UTC** 執行，也支援在 Actions 頁面手動觸發
- 推送至 `main` 時，只有同時修改 `actions/*.py` 並在提交訊息中加入 `[update-rules]` 才會執行更新。自動產生的清單不會觸發下一輪。
- 先逐一檢查來源，再合併去重。傳輸不完整、規則格式錯誤、宣告數量不符或過濾後沒有有效規則時，整批停止。
- 四類規則與 README 計數會在同一任務中更新，並透過一次提交統一推送
- Dola 自行維護的規則位於 `actions/ai_rule.py` 頂部的 `DOLA_RULES`；產生的 `lists/AI.list` 優先列出 Dola，再聚合兩個上游來源
- AI 規則更新時間沿用 `# Updated time: YYYY-MM-DD` 格式（UTC 日期），訂閱網址保持不變
- 並行鎖確保同一時間只有一個更新任務執行；重複觸發可安全合併等待
- `actions/source_counts.json` 記錄各來源過濾後、跨來源去重前的相異規則數。單一來源至少減少 2 條且降幅達 10%，或合併清單降幅達 20%，就會暫停發布。發布前重新比對最新的 `main`，並核對檔頭與三種語言的 README 數量。
- 確認是正常縮減後，在 Actions → Update all rules 選擇 `main` 手動執行，依紀錄填寫 `approved_counts`（例如 `ChinaMax/Alibaba.list=1200,AI=85`）。來源與合併清單分別核准，僅限確切數量，無法略過內容檢查。
- README 中的計數文字與規則腳本存在固定匹配關係，請勿隨意修改計數標籤

> 說明：本倉庫不額外提供 DNS 洩漏最佳化，實際 DNS 行為取決於 Shadowrocket、系統及網路環境。模組可能依賴第三方腳本，使用前請自行評估相容性與風險。

### 規則來源鳴謝

- 去廣告規則：[Cats-Team/AdRules](https://github.com/Cats-Team/AdRules) · [privacy-protection-tools/anti-AD](https://github.com/privacy-protection-tools/anti-AD)
- 中國直連規則：[whatshub.top](https://whatshub.top/) · [yfamilys.com](https://yfamilys.com/)
- 全球代理規則：[yfamilys.com](https://yfamilys.com/)
- AI 規則：[ddgksf2013 Ai.yaml](https://ddgksf2013.top/filter/Ai.yaml) · [ddgksf2013 AppleIntelligence.list](https://raw.githubusercontent.com/ddgksf2013/Filter/refs/heads/master/AppleIntelligence.list) · 自行維護的 Dola 規則

---

## 🇺🇸 English

A collection of Shadowrocket configurations, rule sets, and modules for overseas access, return-to-China routing, ad blocking, China direct connections, and global proxy routing.

### Features

- 🚀 **Four profiles** - Choose a default proxy, selective proxying, mainland media access, or home network access.
- 🛡️ **Ad-blocking rules** - Aggregates multiple upstream sources, then filters, deduplicates, and sorts them
- 🇨🇳 **China direct rules** - Covers popular mainland China services, media, IP ranges, and ASNs
- 🌍 **Global proxy rules** - Covers GitHub, Telegram, streaming media, and other commonly used global services
- 🤖 **AI rules** - Aggregates locally maintained Dola rules, general AI rules, and Apple Intelligence rules
- 🧩 **Utility modules** - Includes app ad blocking, feature-enhancement scripts, and Apple telemetry blocking
- 🔄 **Daily automatic updates** - GitHub Actions updates rule files and their counts in this README
- 📱 **Direct subscriptions** - Import configurations, rule sets, and modules into Shadowrocket through Raw links

### Configuration Files

| Scenario | Description | Configuration |
|:---:|---|:---:|
| **Overseas access** | Connects mainland China services directly and proxies other traffic by rule | [Across_GFW.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Across_GFW.conf) |
| **Selective proxy** | Connect directly to mainland services, proxy destinations on the global list, and use direct connections by default | [Across_GFW_Global.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Across_GFW_Global.conf) |
| **Return to China** | Proxies mainland China media services and connects other traffic directly | [Back_CN.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Back_CN.conf) |
| **Home network** | Proxy home network traffic and connect directly elsewhere | [Go_Home.conf](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/Go_Home.conf) |

Both Across profiles use `RES` for AI rules. Configure a node or policy group with that name, or replace it with an existing policy. Public profiles disable MITM by default and contain no certificates or passwords.

For `Go_Home`, choose a node that can reach your home network. It proxies `192.168.0.0/16` and the `home.arpa`, `lan`, and `intranet` suffixes. Adjust the routes if the local subnet overlaps.

### Rule Subscriptions

| Rule | Current Count | Description | Subscription |
|:---:|:---:|---|:---:|
| **AI** | AI merged rule count: **116** | Dola, general AI, and Apple Intelligence rule set | [Subscribe](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/AI.list) |
| **FuckAD** | FuckAd merged rule count: **244693** | Ad-blocking rule set | [Subscribe](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/fuck_ad_sr.list) |
| **ChinaMax** | ChinaMax merged rule count: **52330** | Mainland China direct-connect rule set | [Subscribe](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/china_max_sr.list) |
| **GlobalProxy** | GlobalProxy merged rule count: **52176** | Global proxy rule set | [Subscribe](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/lists/global_proxy_sr.list) |

### Module Downloads

| Module | Description | Download |
|:---:|---|:---:|
| **FuckAppsAD** | Removes ads from Moji Weather, Caiyun Weather, China Unicom, WeChat, Quark, 12306, Xianyu, Amap, and other apps | [Download](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/fuck_apps_ad_sr.sgmodule) |
| **FuckAppsVIP** | Integrates scripts for Endel, AdGuard, CamScanner, Youdao Dictionary, Baidu Cloud, ICL Earthquake Warning, Bodian Music, Judou, Caiyun Weather (≤ 7.20.2), and more | [Download](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/fuck_apps_vip_sr.sgmodule) |
| **AppleSystemBlock** | Blocks selected Apple telemetry and safe-browsing domains | [Download](https://raw.githubusercontent.com/uxudjs/Shadowrocket/refs/heads/main/modules/apple_block_sr.sgmodule) |

### Installation

#### 1. Import a Configuration

1. Copy the required configuration link
2. Open Shadowrocket and go to **Config**
3. Tap the **+** button in the upper-right corner, paste the link, and download it
4. Select the configuration and adjust policies for your actual proxy nodes

#### 2. Add a Rule Subscription

1. Open **Config** → **Rule Set**
2. Tap the **+** button in the upper-right corner
3. Paste the rule subscription link and download it

#### 3. Add a Module

1. Open **Modules** on the home screen
2. Tap the **+** button in the upper-right corner
3. Paste the module link and download it
4. Before enabling modules with scripts or rewrites, make sure the MITM certificate is correctly configured and trusted

### Automatic Updates

- One unified rule workflow runs every day at **19:00 UTC** and can also be triggered manually from the Actions page
- To request an update on a push to `main`, change a file matching `actions/*.py` and include `[update-rules]` in the commit message. Generated lists cannot trigger another update.
- Each source is validated before merging. Partial transfers, malformed rules, incorrect declared counts or zero usable rules after filtering stop the entire batch.
- All four rule sets and README counts are updated in one job and pushed in a single commit
- Maintain Dola rules in `DOLA_RULES` at the top of `actions/ai_rule.py`; the generated `lists/AI.list` lists Dola first, followed by rules from the two upstream sources
- AI update dates use the existing `# Updated time: YYYY-MM-DD` format (UTC date), and the subscription URL stays the same
- A concurrency lock allows only one update job to run at a time; duplicate triggers can safely coalesce
- `actions/source_counts.json` tracks unique rules per source after filtering and before cross-source deduplication. A source losing at least 2 rules and 10%, or a merged list losing at least 20%, pauses publication. The workflow rechecks against the latest `main`, the list headers and all three README counts before pushing.
- For intentional reductions, run Actions → Update all rules on `main` with the exact logged `approved_counts` (e.g. `ChinaMax/Alibaba.list=1200,AI=85`). Source and list approvals are independent. Neither can bypass content checks.
- README count labels are fixed matching keys used by the rule scripts; do not rename them casually

> Note: This repository does not provide additional DNS leak optimization. Actual DNS behavior depends on Shadowrocket, the operating system, and the network environment. Some modules depend on third-party scripts; review compatibility and risks before use.

### Acknowledgements

- Ad-blocking rules: [Cats-Team/AdRules](https://github.com/Cats-Team/AdRules) · [privacy-protection-tools/anti-AD](https://github.com/privacy-protection-tools/anti-AD)
- China direct rules: [whatshub.top](https://whatshub.top/) · [yfamilys.com](https://yfamilys.com/)
- Global proxy rules: [yfamilys.com](https://yfamilys.com/)
- AI rules: [ddgksf2013 Ai.yaml](https://ddgksf2013.top/filter/Ai.yaml) · [ddgksf2013 AppleIntelligence.list](https://raw.githubusercontent.com/ddgksf2013/Filter/refs/heads/master/AppleIntelligence.list) · Locally maintained Dola rules

---

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=uxudjs/Shadowrocket&type=Date)](https://star-history.com/#uxudjs/Shadowrocket&Date)