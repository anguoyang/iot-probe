# 发布稿包 v0.1（草稿，未发布 — 发布前逐个平台核自推广规则）

## GitHub 仓库

- 仓名建议：`iot-probe`（组织 micromotion-labs 或个人号，发布时定）
- 一句话描述：Read-only Modbus TCP probe that auto-detects byte order / word swap / address offset and exports a point list. No writes, ever. Pure Python, zero dependencies.
- Topics: modbus, bacnet, building-automation, plc, diagnostics, system-integrator
- README 用仓内现版，含诚实边界（仿真器验证、过滤较粗、无真机）— 不许删，诚实就是这个品类的信任货币。

## Reddit r/BuildingAutomation 帖（标题+正文）

Title: I got tired of guessing byte order on site, so I wrote a read-only probe that tries all of them

Body:
Every Modbus job, same ritual: read two registers, get garbage, then spend 20 minutes cycling through byte order / word swap / "is it 40001 or 40000?" on a ladder with a laptop.

I wrote a small free tool that does the guessing for you. It scans unit IDs, reads the registers, tries ABCD/BADC/CDAB/DCBA automatically, flags which interpretation gives a physically plausible value, and exports a point list to CSV. Read-only — it physically cannot write, only FC03/FC04 exist in the code. Pure Python, no dependencies, runs on Windows/Mac/Linux.

Honest limits: TCP only for now, tested against a built-in simulator because I don't own the hardware — which is partly why I'm posting. If you run it against a real device and it gets your device wrong, send me the diagnostics output and I'll fix the interpretation engine for your model first.

Repo link in comments if mods allow / [按版规决定是否正文放链]

What it does NOT do: no BACnet yet (that's the planned Pro version if enough people actually want this), no pretty dashboards, no cloud.

## Reddit r/PLC 帖（角度换成排障）

Title: Free read-only Modbus TCP scanner that auto-detects word order — looking for real-device testers

Body: 同上正文，按 r/PLC 口吻微调首段为 PLC 调试场景；核心信息、诚实边界、求真机反馈三点不变。发布前按两版各自的 self-promotion 规则核一遍再发，时间错开，不同一天双发。

## Node-RED Forum 帖（角度换成社区回馈）

Title: Small free tool for the "one dead slave stalls everything" problem — register interpretation probe

要点：不卖东西、给排查思路 + 工具、请有真设备的人帮忙验解释引擎。论坛重技术轻推广，正文先讲字节序定层方法，最后一段才提工具。

## 发布纪律

- 三个平台错时发布，间隔 ≥48 小时，先发 r/BuildingAutomation（人群最对口）
- 每帖发布后 14 天计数窗口从首帖日起算，统一记到验证台账（下载/star/具体问题数/早鸟付款或具名意向）
- 评论区有人报真机问题：24 小时内响应，修好后回帖贴结果 — 这是钓鱼主路的收口动作
- 平台警告即停，照既有宣传红线
