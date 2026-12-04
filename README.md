# bobo-rules
rules mod for vpn

## 安卓狗狗加速 3 手机规则

在安卓狗狗加速 3 的「规则 → ＋ 远程规则」添加订阅，选择表中的策略并勾选启用。ChatGPT 在同一节点全局可用、规则模式不可用时，可将「ChatGPT 专用」放在第一位。它只用普通域名规则匹配 Android 客户端、登录验证、会话与资源域名。

| 顺序 | 远程规则 | 手机策略 |
| --- | --- | --- |
| 1 | [ChatGPT 专用](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/bobo-chatgpt-proxy.list) | `PROXY` |
| 2 | [国内直连](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/bobo-cn-direct.list) | `DIRECT` |
| 3 | [无敌](https://raw.githubusercontent.com/z2033951027-byte/bobo-rules/main/compat-tests/bobo-proxy-candidate-v1.list) | `PROXY` |

「国内直连」包含微信消息、支付、图片和超星学习通登录、课程、视频、网盘所用的域名，也覆盖常用购物、音视频、地图服务和局域网。能识别安卓应用身份的客户端还可按微信和学习通的包名直连。其他国内域名和地址通过客户端的 GeoSite 和 GeoIP 库匹配。所有订阅均未命中的请求由客户端后续规则处理。

在 Mac 的独立 Mihomo v1.19.33 内核上对「国内直连」「无敌」两份文本按顺序加载，用单独的默认出站区分「明确命中直连」和「均未命中」。148 项 TCP 和 5 项 UDP 分流验证通过，包括微信消息、支付、图片、学习通登录与课程、国内 IPv4 / IPv6 和海外代理对照。安卓真机的应用身份识别与应用内收发仍待验证。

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
