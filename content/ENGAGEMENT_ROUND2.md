# 主动出击第二批 · 候选普查（2026-12-09 晚，只搜集登记，未发）

普查范围：r/BuildingAutomation＋r/HVAC，站内搜索 modbus/bacnet/rs485/register/gateway/integration（按 New），窗口 2026-11-29～12-09，逐帖读评论判结案。r/PLC 已因规则 1 出局，不再搜。

## 候选（3 条，全在 r/BuildingAutomation）
1. **Johnson Control EASY IO**（强对口）https://www.reddit.com/r/BuildingAutomation/comments/1ygoagh/johnson_control_easy_io/
   【12-11 全文复核修正】评论实际 10 条（普查时按搜索口径记 3 条，不准）。楼主追问的 Sedona 问题已被 Naxster64 回答、monoclestheblind 补了 FC20 原生 MS/TP 拨码关键澄清，楼主两次致谢（最近 12-10 11:54 UTC）——主问题已结案。剩余可补的只有一处没人说清的：FC20 作 FW-14 扩展 IO（Modbus 模式）时 BACnet 块该放 FW-14 的 Sedona 里、不是每台 FC20 里。回复稿见 REPLIES_ROUND2.md；帖在降温，发出时点由硬门裁定决定，拖久了价值会掉。
2. **Bayweb to niagara**（中对口，原则已答未确认）https://www.reddit.com/r/BuildingAutomation/comments/1yfbtvz/bayweb_to_niagara/
   2 天前、3 评论。Bayweb 集成进 Niagara，前人已给 REST API＋HTTP Card＋JSON toolkit 路线，楼主未确认。我方能补：一个具体的 REST/JSON 例子与映射。价值中等。
3. **IoT electrical metering solution suggestion**（边缘：选型帖非故障帖）https://www.reddit.com/r/BuildingAutomation/comments/1ybpewm/iot_electrical_metering_solution_suggestion/
   6 天前、10 评论。VRF 分户电计量进 JACE，已有 LG/Setra/eGauge 建议、未定案。我方能补：哪家 Modbus/BACnet 点表最干净的对比。选型帖与漏斗 A 档（定层/留证）不完全合，列备选。

## 空手
- r/HVAC：近 10 天六个词全无新帖（最近的 Modbus 帖是一个月前的吐槽帖）。

## 附记
- BA 首帖评论数 12→13（普查时顺带看到），增长复查仍按 12-11 晚执行。

## 状态
- 2026-12-11 用户裁定硬门部分解除（禁 AI 社区不碰、清白社区解禁）。1 号 EasyIO 回复：监督签字＋deai 过闸双签后已发——2026-12-11 06:23 JST，permalink https://old.reddit.com/r/BuildingAutomation/comments/1ygoagh/johnson_control_easy_io/19txi50b50wo5/ ，回读全文与定版一致，72h 观察至 12-14 ~06:23。
- 2 号 Bayweb、3 号计量选型：待写稿送签（两签齐才发）。

## 2026-12-12 晚普查回读（浏览器实查 22:07–22:41 JST）
- **Bayweb 帖全文回读后降级**：实际 4 条评论，Relevant_Throat_7277 已给出完整走法（API 凭据/端点先行、先拉原始响应、小点集先行、陈旧值看时间戳、只读验证不写回）——我方原计划补的点（只读优先、陈旧值）已被覆盖，且 Bayweb 是 API/JSON、非我方工具的 Modbus/BACnet 扫描面，硬回价值低。**建议放弃 2 号**，待监督确认。
- **BA 近 3 天（12-10～12）新帖**：合格候选仅 1 条——Distech ECY-S1000 二手机上手帖（u/thesmokedjoint，12-10，13 评论）：https://www.reddit.com/r/BuildingAutomation/comments/1yhgeoi/picked_up_some_distech_ecys1000_controllers_and/ 问复位、授权会不会锁、要什么软件、支不支持 Modbus/BACnet。属接管类（漏斗 A 档边），写稿前须先核 Distech 授权事实、不许编。
- **Node-RED 论坛近 14 天 Modbus**：仅 2 条——①原生库无编译链安装（功能请求，非求助）https://discourse.nodered.org/t/support-installation-of-native-libraries-on-targets-without-c-compiler-tool-chain/102351 ；②Nibe 热泵 Modbus TCP 连不上、Address 栏不会填（11-27 开帖、12-12 仍在回复）https://discourse.nodered.org/t/node-red-contrib-nibetcp/102254 ——②可作论坛回复候选（讲清 Modbus TCP 地址＝IP:端口＋unit id），须登录后才发、与第三帖共用登录卡点。
- **自家社区访客复取**：r/PracticalIoT 周访客 3（与 12-08 持平）、r/IndustrialIoTField 2（12-08 为 1）；两家近 7/30 天发帖均为 0。按预设判定（两家均 <10）：**停投种子帖、社区保留不删**，监督 2026-12-12 已签字确认。
- **Distech 回复已发**：监督签字＋过闸（强/弱痕迹 0）后，2026-12-12 23:09 JST 以 jackyintokyo 发出，permalink https://old.reddit.com/r/BuildingAutomation/comments/1yhgeoi/picked_up_some_distech_ecys1000_controllers_and/19u0j9dxhcy77/ ，回读与签字稿逐字一致；稿存 REPLIES_ROUND3.md、事实底稿 DISTECH_FACTS.md。72h 观察至 12-15 ~23:09。

## EasyIO 72h 观察终态（2026-12-14 07:15 只读复查）

- 我方评论 score **2**；帖子总评论 12。
- **楼主 CharacterInspector28 于 2026-12-11 12:35 JST 直接回复我方评论**，原文："Thank you for this information. Just a question, is sedona a licensed software?"（1 分，无下层回复）。本线复查曾漏看此条（只看分数未看楼层），12-14 才发现，已报监督与主会话。
- 全帖 12 条评论通读：无 AI/bot/spam/自推指控，账号扣分 0。
- 追答稿已备（REPLIES_ROUND2.md 第 2 件），走两签中。

## EasyIO 追答已发（2026-12-14 07:19 JST）

- 双签齐：监督签＋过闸签（强 0／弱 0）。
- 发出链接：https://old.reddit.com/r/BuildingAutomation/comments/1ygoagh/johnson_control_easy_io/19u2xbdd4yo2t/
- 回读与定版逐字一致；无其他动作（无投票、无其他发言）。
- 后续：随日常复查顺带看楼主有无再回，不单设观察窗。

## Node-RED 论坛第三帖已发（2026-12-15 00:28 JST）

- 链接：https://discourse.nodered.org/t/pre-checking-modbus-registers-before-wiring-them-into-a-flow/102394
- 登录方式：用户本人接管浏览器点「Log in with GitHub」完成（账号 anguoyang，GitHub 关联新建）；回读标题/分类（Share Your Projects）/正文五段与双签定版逐字一致（Repo 裸链被 Discourse 渲染成 GitHub 预览卡，属平台渲染、非文本变更）。
- Nibe 回复（两签齐）已紧接着派出发布，回读后补记。

## Nibe 回复已发（2026-12-15 00:29 JST）

- 链接：https://discourse.nodered.org/t/node-red-contrib-nibetcp/102254/7 （帖内第 7 楼，anguoyang）
- 回读与双签定版逐字一致；无其他动作。论坛两件（第三帖＋Nibe）全部落地，登录卡点销项。
