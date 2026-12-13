# 主动出击第二批 · 回复稿 1（EasyIO）— 送签包

## 目标帖（2026-12-11 全文只读复核）
- r/BuildingAutomation「Johnson Control EASY IO」，楼主 u/CharacterInspector28
- https://www.reddit.com/r/BuildingAutomation/comments/1ygoagh/johnson_control_easy_io/
- 原问：FC20 从站经 FW-14 拉进 Niagara（BACnet IP），点位会不会自动变 BACnet 点。
- 现状：主问题已结案——Naxster64 答了 Sedona 里加 BACnet 块，monoclestheblind 补了 FC20 原生 BACnet MS/TP 拨码澄清，楼主两次致谢（最近 12-10 11:54 UTC）。
- 没人说清的一处：Practical_Push_456 说「每个 DDC 都要放 bacnet block」，但楼主的拓扑里 FC20 是 FW-14 的扩展 IO（Modbus 模式），块应该放 FW-14 的 Sedona 应用里，FC20 本身对 Niagara 不可见。本稿只补这一处＋点位改名的工时提醒，不重复已答内容。

## 回复稿（冻结待签，硬门解除后发）
One thing worth pinning down, since your FC20s sit behind the FW-14: if they're wired up as expansion IO in Modbus mode, the BACnet blocks don't go in the FC20s. They go in the FW-14's Sedona sheet, one server object per point you want Niagara to see, wired to the value coming in from the FC20. Niagara discovers the FW-14 as the BACnet IP device. The FC20s stay invisible behind it.

Budget some time for naming too. Everything lands with generic names, so you'll be relabeling against the panel schedule inside Niagara. On a maintenance job that part usually eats more time than adding the blocks.

## 送签三件套
### ① 社区规则核对
r/BuildingAutomation（COMMUNITY_RULES.md，2026-12-09 核查）：规则仅 2 条（招聘带薪资、禁转卖零件），无 AI 禁令、无自推/外链禁令、无标题格式与账号门槛。本稿纯帮忙回复，不撞任何一条。
### ② deai 留痕＋真人感自评
- 标记的痕迹：初稿有「not X, but Y」式先否定再肯定，已改成直陈；删掉一处三连列举（discovery/命名/校验）只留命名一点；结尾原有一句总结式金句，已删。
- 改写：全稿只讲一个点（块放哪）＋一个提醒（改名工时），细节用楼主帖里的原词（FW-14、FC20、Sedona、Niagara），口语缩略保留。
- 复核零漂移：事实只来自原帖与评论串已确立的内容（FC20 拨码模式、Sedona 块、Niagara discovery），没有新增楼主没提过的设备或参数。
- 真人感自评：像。语气是同行顺手补一句的口吻，没有教学腔、没有分点、没有产品痕迹。风险点：帖子已降温，此时补回复略显晚到——如实标注，不影响真实性。
### ③ 范围清单
- 做什么：在该帖下发一条顶层回复，只补「BACnet 块在该拓扑里放 FW-14」＋改名工时提醒。
- 绝不做什么：不带任何链接、产品名、工具名、价格；不提自家原型；不回复串里其他人的政治玩笑支线（spyware 那几条）；不点赞刷存在。
- 边界：只在 r/BuildingAutomation 这一帖、回复这一种形态；发出后按 ENGAGEMENT 登记逐条对账，72h 无反应不追加。

## 2. EasyIO 帖追答：Sedona 是否收费授权（楼主 CharacterInspector28 于 2026-12-11 12:35 JST 提问）

事实底稿（2026-12-14 检索核实）：①Sedona Framework 本体由 Tridium 以 Academic Free License 3.0 开源、免版税（sedona-alliance.org 许可证页）；②Sedona 应用无运行时授权费（Contemporary Controls 产品介绍文档原文）；③EasyIO 的编程工具是 CPT Tools，JCI 官方称其为开源软件，EasyIO 口径为「No licensing fees」、授权与年维护含在控制器一次性价格内（JCI FW-14 官方产品页）。

定版回复（英文，待两签）：

> No license to buy, at least not for what you're doing. Sedona itself is open source. Tridium released the framework under the Academic Free License and there are no runtime licenses on Sedona apps.
>
> The tool is usually where the money comes in, but on EasyIO you don't use Tridium's workbench anyway. The FWs are programmed with CPT Tools, which Johnson Controls gives away as open source, and EasyIO's whole pitch is that licenses and maintenance are baked into the price of the controller. A secondhand FW-14 doesn't need any license top-up before you can program it.

范围：只答授权问题，不带产品/链接；未核项（Neo 系列 EP 工具授权口径）不写。

过闸：2026-12-14 通过（强痕迹 0、弱痕迹 0，签字＝过闸对话 9574a18f）。监督签待齐，齐后发出。
