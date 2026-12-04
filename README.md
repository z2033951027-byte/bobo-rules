# bobo-rules
rules mod for vpn

## 安卓狗狗加速 3 通用分流

### 单链接

在「规则模式 → 规则 → ＋ 远程规则」添加 [通用单订阅](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/bobo-one.list)，策略选 **PROXY**。使用单链接时只勾选这一项。之前的三条可以保留，以便切回。

这份订阅从下方三个清单一起生成。优先海外域名直接命中代理；其余请求只有在未命中国内规则、同时满足原代理兜底时才命中代理。国内域名和网段由客户端未命中后的直连出口承接。局域网、IPv4、IPv6 同样按原顺序判断。

单链接要求远程规则解析器支持完整的 Mihomo classical 文本逻辑，且未命中时走 DIRECT。其末条表达式内联国内域名和网段，当前该行约 484 KB。安卓狗狗 3 的公开资料未确认这项解析能力或默认出口。

独立的 Mac Mihomo 1.19.33 对三条和单条使用相同 DNS 与目的地址进行对照，175 个 TCP 和 5 个 UDP 样本出口全部一致，包括学习通域名解析到海外、海外域名解析到大陆、未知域名没有 DNS 答案。测试用独立的本地出口记录未命中，按回落 DIRECT 的口径比对。手机端导入、实际出口和长期稳定性仍待实测。

### 三条订阅

手机选「规则模式」，在「规则」里按下面的顺序勾选三条远程规则。「国内直连」沿用原 URL，在手机上刷新即可。原「无敌」可以编辑 URL 改成第三条，第三条策略仍为 PROXY。已经添加的 ChatGPT 专用规则可以取消勾选。

| 顺序 | 订阅 | 策略 |
| --- | --- | --- |
| 1 | [常用海外服务](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/bobo-overseas-priority.list) | PROXY |
| 2 | [国内直连](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/bobo-cn-direct.list) | DIRECT |
| 3 | [其余走节点](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/bobo-proxy-fallback.list) | PROXY |

第一条让常用的搜索、社交、视频、开发和 AI 服务直接选择当前节点，即使本地 DNS 给出国内地址。第二条根据国内域名、局域网和大陆 IPv4/IPv6 网段选择直连，涵盖微信、学习通和校园、购物、支付及音视频服务。第三条接住其余带点的域名和 IPv4/IPv6 目的地址，新海外站点也会走节点。国内外 CDN 共用域名时，实际分流取决于匹配顺序和解析结果。

文本逐行列出 DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD 或 IP-CIDR。国内数据来自本仓库固定版本的 bobo-final-proxy.json，辅以手机常用域名。在仓库根目录运行 `python3 scripts/build_android.py` 可重新生成三份文本和单链接。它们随仓库提交发布。Android 客户端何时刷新由客户端决定。

本次在独立的 Mac Mihomo 规则模式下回放 167 项 TCP 和 5 项 UDP，涵盖已知国内外域名、未知国内外地址、局域网以及 IPv4/IPv6。测试验证了规则选择的出站。安卓真机导入、实际 DNS 与节点长期质量需在手机上验证。

## 分流规则 2.3.3（2026-11-18）

基线是 main 的 01a24d8。正式入口为 sing-box 单个 PROXY 规则集，未命中时由宿主走 DIRECT。订阅、节点、策略组和手动切换均由客户端管理。2.3.3 版本曾将手机文本与 JSON 对齐并离线核验 81 项。当前手机文本的版本和验证范围见上节。同目录的 logic-probe 用于格式探测。

| 调整 | 原因及范围 |
| --- | --- |
| 为 edge-byted.com、haimian.com、alivecdn.com、wesure100.com、ydshengxue.com 及其子域补直连 | 基线实测均命中代理。五域分别来自字节、阿里、腾讯、网易的社区规则，固定版本 SagerNet 国内集也逐一命中。沿用原国内域名与 IP 数据，只补已复核项。 |
| 为 fonts.googleapis.com、fonts.gstatic.com、fontfiles.googleapis.com、connectivitycheck.gstatic.com、dl.google.com、dl.l.google.com 补精确直连例外 | 六个主机均在原国内域名库。原来的代理优先项覆盖了它们。仅放行字体、软件下载和联网检测六个主机，Google 登录、地图和未列名子域沿用原策略。 |
| 精确补入 home.arpa | 原规则覆盖子域，却把区域名称本身交给代理。补齐家庭网络保留域名边界。 |

Windows amd64 官方 sing-box 1.14.2 对候选 JSON 完成编译、SRS v1 文件头检查和反编译。原版与候选二进制逐条比较 81 个离线输入，候选通过 81 项，17 项按预期从代理变为未命中。仓库工作流的 verification.json 记录每个目标、期望与实际匹配。测试中的 cdn 子域用于验证标签边界，不代表实际线上端点。

基线 JSON、SRS 和构建脚本可从 01a24d8 取回。使用同一版本的 sing-box 可执行以下只读复核（输出文件请放在临时目录）。rule-set match 的结果以输出中是否出现 match rules.[0] 判定，未命中也可能正常退出。

```text
sing-box rule-set compile --output <临时目录>/candidate.srs bobo-final-proxy.json
sing-box rule-set match --format binary bobo-final-proxy.srs fonts.gstatic.com
sing-box rule-set match --format binary bobo-final-proxy.srs accounts.google.com
```

未验证客户端导入、实际 DNS/FakeIP、域名和解析 IP 同时出现时的最终出站、手机或 Windows 软件连通性、节点切换耗时。单独的 IP 连接仍按原 IP 规则匹配。线上产物由仓库原有的 Build Bobo Rules 工作流编译和验证。

依据见 [sing-box 规则格式](https://sing-box.sagernet.org/configuration/rule-set/headless-rule/)、[复核的 SagerNet 国内规则](https://github.com/SagerNet/sing-geosite/blob/f845ad54a708500aa9c76be84cfaa04cc7141edd/geosite-cn.srs)、[应用域名来源](https://github.com/v2fly/domain-list-community/tree/bc3a8f5e24792303cf82bfff33b1ff164a0e4b3c/data)、[RFC 8375](https://www.rfc-editor.org/rfc/rfc8375)。
