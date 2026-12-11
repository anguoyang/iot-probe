# 主动出击 · 第一轮清单（2026-12-09）

## 普查范围（先范围、后数字）
- Reddit 站内搜索（按 New 排序、限社区内）：r/PLC（modbus／modbus float／register／rs485／communication problem）、r/BuildingAutomation（bacnet／discovery／modbus）、r/HVAC（bacnet／modbus），逐帖开读评论判是否已结案。
- 厂商社区：Rockchip 一带（Radxa 论坛＋t.rock-chips.com 关键词检索）、高通一带（QDN／社区关键词检索）。
- 扫到真求助/排障帖：Reddit 9 条；Rockchip 弱对口 1 条；高通 0 条。

## 候选（按对口度排序）

### 第一批（拟先回，4 条）
1. **r/PLC — Delta HMI No data polling from Gateway BL102**（5 天前，3 评论，未结案）
https://www.reddit.com/r/PLC/comments/1ycgtm9/delta_hmi_no_data_polling_from_gateway_bl102/
接话：网关网页能看到值＝网关侧通；断点在 HMI 轮询的地址基（40001 基准）与功能码（03/04 选错）——用一个中立读取工具读同一寄存器，把网关和 HMI 两边分开定层。纯帮忙，不带产品。
2. **r/PLC — Micro850 to PowerFlex 525 Modbus RTU, Error ID 55**（10 天前，18 评论，未确认修复）
https://www.reddit.com/r/PLC/comments/1y7uoe9/micro850_to_powerflex_525_modbus_rtu/
接话：终端/A-B/波特率前人已说全，只补没人说的那步——拿 USB-RS485 在总线上听：驱动器是沉默还是回异常码，沉默查物理层、回码查参数层，一步分层。不重复已有答案。
3. **r/BuildingAutomation — Can you deceipher Automated Logic?**（6 天前，22 评论，仍在进行）
https://www.reddit.com/r/BuildingAutomation/comments/1ybcjm2/can_you_deceipher_automated_logic/
接话：接管老系统的顺序活——先 Who-Is 枚举设备、读 Device 对象清单把点位对回压缩包里的地址表；点表考古正是 Pro 的方向，第一条只讲方法。
4. **r/PLC — How do you test SCADA/PLC integration before hardware?**（11 天前，6 评论，讨论帖）
https://www.reddit.com/r/PLC/comments/1y7hstb/how_do_you_test_scadaplc_integration_with_field/
接话：我们真造过仿真器——讲仿真器能证明什么（帧格式、轮询逻辑）、证明不了什么（字节序/偏移必须对厂商文档、真机才算数），诚实边界反而立可信度。

### 第二批（备选，3 条）
5. **r/BuildingAutomation — Carel PCOnet card, MS/TP 整网掉线**（19 天前，47 评论，未结案）
https://www.reddit.com/r/BuildingAutomation/comments/1y0h3yj/carel_pconet_card/
接话：只讲抓包看令牌轮转找重复 MAC 的经验，绝不暗示工具有此功能；评论已多、帖已凉，优先级低。
6. **r/BuildingAutomation — Write Access denied（Carrier＋Niagara）**（20 天前，23 评论）
https://www.reddit.com/r/BuildingAutomation/comments/1xzmpvz/write_access_denied/
接话：写优先级前人已提；可补的是先读回点的 commandable/relinquish_default 属性确认点本身可写，再谈优先级。帖凉，备选。
7. **r/PLC — OpenTherm to PLC integration**（16 天前，9 评论）
https://www.reddit.com/r/PLC/comments/1y3g9tp/opentherm_to_plc_integration/
接话：Modbus-OpenTherm 网关选型的坑（OpenTherm 是主从电压环、网关只做桥）。与诊断主线关系弱，备选末位。

### 排除（2 条，写明理由）
- r/PLC Kepware S7 符号加载错误：西门子/Kepware 生态，非 Modbus/BACnet 诊断，不对口。
- r/PLC Profibus slave deactivated：Profibus 协议，不在射程。

## 具名重点社区
- **Rockchip 官方社区一带**：扫到 1 条弱对口——Radxa 论坛《Cubie A5E + Waveshare RS485 CAN HAT, RS485 方向控制》（2026-03，问题是设备树/驱动层的 DE 引脚控制，与我方协议层诊断只沾边）：https://forum.radxa.com/t/integrating-radxa-cubie-a5e-with-waveshare-rs485-can-hat-b-seeking-advice-on-device-tree-rs485-auto-direction/30578 ；t.rock-chips.com 本轮未扫到对口帖。如实记录，不凑数。
- **高通官方社区一带**（QDN/AI Hub 社区）：本轮未扫到对口帖（该社区以移动/AI 开发为主，无 Modbus/BACnet 现场诊断类求助）。如实记录。

## 执行口径
第一批 4 条逐条写回复稿 → 过 deai_writing → 监督收尾签字 → 再发；纯帮忙形态、默认不带链接不带产品，警告/投诉信号立即停。

## 互动效率三条（用户 2026-12-09 补令，落字执行）
1. **跟进要快**：发出后有人回复，2 小时内（06:00–22:00 JST）接话跟进，不许隔夜才回。
2. **观察窗要短**：每条帖 72 小时看反应（接话/追问/主页访问），没反应的不恋战、不追加投入。
3. **下一批用数据选**：只打已出反应的同类帖和同社区，没效果的类型直接停。

## 效果登记（按帖逐条，汇总经监督报总管）
| 帖 | 发出时间 | 72h 反应 | 跟进记录 |
|---|---|---|---|
| r/PLC Delta HMI×BL102 https://old.reddit.com/r/PLC/comments/1ycgtm9/delta_hmi_no_data_polling_from_gateway_bl102/19tuourbagejn/ | 2026-12-09 16:29–16:33 JST | **已删除**（用户 2026-12-11 裁定保号）：删除后回读验证——单评论链接重开显示「there doesn't seem to be anything here」（2026-12-11 浏览器复核） | 发出时无警告/删除 |
| r/PLC Micro850×PowerFlex https://old.reddit.com/r/PLC/comments/1y7uoe9/micro850_to_powerflex_525_modbus_rtu/19tuovgrkyqtf/ | 2026-12-09 16:29–16:33 JST | **已删除**（同上，回读同为不存在） | 发出时无警告/删除 |
| r/BuildingAutomation ALC 接管 https://old.reddit.com/r/BuildingAutomation/comments/1ybcjm2/can_you_deceipher_automated_logic/19tuow2g5pyn4/ | 2026-12-09 16:29–16:33 JST | 观察中 | 发出时无警告/删除 |
| r/PLC 无硬件先测 SCADA https://old.reddit.com/r/PLC/comments/1y7hstb/how_do_you_test_scadaplc_integration_with_field/19tuowlj9jp42/ | 2026-12-09 16:29–16:33 JST | **已删除**（同上，回读同为不存在） | 发出时无警告/删除 |

## 2026-12-11 05:41–05:44 复查（浏览器只读，5 帖全开）
- 4 条回复帖：我方评论下新回复全 0；Delta 帖评论 4、Micro850 帖 19、ALC 帖 23、SCADA 帖 8。SCADA 帖我方评论 score 0（赞率 18–30%，被踩，无文字质疑）。
- BA 首帖：浏览 6,532（12-08 为 5,760）、score 12、评论 13、赞率 73.1%、分享 2。12-09 有 bacmod 在我方评论下留一条技术建议（读 Device Object 的 Object_List＋ReadPropertyMultiple）——是给建议、不是提问，不计具名问题。
