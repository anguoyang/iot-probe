# 发布稿包 v0.3（草稿，未发布 — 发布前逐个平台核自推广规则）

更新：2026-12-05 16:37 JST。v0.3 已落地（commit 81f76a2，自测 24/24：v0.2 的 16 项 + v0.3 新增 8 项，本地复跑核实）。v0.1 稿里「暂无 BACnet」已是过期说法，v0.3 已有 BACnet/IP Who-Is 发现 + 单属性 ReadProperty；RTU（CRC、RTU-over-TCP）也已进。以下三稿已按 v0.3 事实改过，旧稿作废。

## GitHub 仓库

- 仓：`github.com/anguoyang/iot-probe`（已公开，v0.3 已推送）
- 一句话描述：Read-only Modbus TCP/RTU probe that auto-detects byte order / word swap / address offset, plus BACnet/IP Who-Is discovery and ReadProperty. No writes, ever. Pure Python stdlib, zero dependencies.
- Topics: modbus, bacnet, building-automation, plc, diagnostics, system-integrator
- README 用仓内现版，含诚实边界（仿真器验证、过滤较粗、无真机）— 不许删，诚实就是这个品类的信任货币。

## Reddit r/BuildingAutomation 帖（标题+正文）— 首发

Title: I got tired of guessing byte order on site, so I wrote a read-only probe that tries all of them

Body:
Every Modbus job, same ritual: read two registers, get garbage, then spend 20 minutes cycling through byte order / word swap / "is it 40001 or 40000?" on a ladder with a laptop.

I wrote a small free tool that does the guessing for you. It scans unit IDs, reads the registers, tries ABCD/BADC/CDAB/DCBA automatically, flags which interpretation gives a physically plausible value, and exports a point list to CSV. Read-only — it physically cannot write, only FC03/FC04 exist in the code. Pure Python, no dependencies, runs on Windows/Mac/Linux. Modbus TCP and RTU (CRC checked, RTU-over-TCP for serial gateways); BACnet/IP Who-Is discovery and single-property ReadProperty are in, full point-list export is the planned Pro version if enough people actually want this.

Honest limits: tested against a built-in simulator only (24/24 self-tests) because I don't own the hardware — which is partly why I'm posting. No native serial port yet, no MS/TP. If you run it against a real device and it gets your device wrong, send me the diagnostics output and I'll fix the interpretation engine for your model first.

Repo link in comments if mods allow / [按版规决定是否正文放链]

What it does NOT do: no pretty dashboards, no cloud, no writes.

## Reddit r/PLC 帖（角度换成排障）— 第二发，间隔 ≥48 小时

Title: Free read-only Modbus TCP/RTU scanner that auto-detects word order — looking for real-device testers

Body: 同上正文，按 r/PLC 口吻微调首段为 PLC 调试场景；核心信息、诚实边界、求真机反馈三点不变。发布前按两版各自的 self-promotion 规则核一遍再发，时间错开，不同一天双发。

## Node-RED Forum 帖（角度换成社区回馈）— 第三发，间隔 ≥48 小时

Title: Small free tool for the "one dead slave stalls everything" problem — register interpretation probe

要点：不卖东西、给排查思路 + 工具、请有真设备的人帮忙验解释引擎。论坛重技术轻推广，正文先讲字节序定层方法，最后一段才提工具。v0.3 新增 RTU 与 BACnet ReadProperty 一并提一句，口径与上两帖一致。

## 发布纪律

- 三个平台错时发布，间隔 ≥48 小时，先发 r/BuildingAutomation（人群最对口）
- 每帖发布后 14 天计数窗口从首帖日起算，统一记到验证台账（下载/star/具体问题数/早鸟付款或具名意向）
- 评论区有人报真机问题：24 小时内响应，修好后回帖贴结果 — 这是钓鱼主路的收口动作
- 平台警告即停，照既有宣传红线
- Reddit 由用户亲手发（既有规矩），Muse 只备稿、不代发

## 发帖窗口（2026-12-05 16:37 JST 核过）

- 现在不要发：此刻是美国东部周六凌晨 02:37、西部周五深夜 23:37，工程师不在版上。
- 建议首发窗口：**周二（12-08）23:00 JST**，正好是美国东部周二早上 09:00，r/BuildingAutomation 上班前刷版的时间。用户周二晚上发一帖即可，不占白天。
- 14 天计数从首帖日（12-08）起算，约 12-22 截止；12-18 复盘时只有约 10 天数据，按验证包口径是中期交账、不是终局，终局在复盘后 14 天内交。
