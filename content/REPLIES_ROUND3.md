# 第三批回复稿 · Distech ECY-S1000（待两签）

目标帖：https://www.reddit.com/r/BuildingAutomation/comments/1yhgeoi/picked_up_some_distech_ecys1000_controllers_and/
事实底稿：DISTECH_FACTS.md（官方安装手册三档复位＋许可证清除/备份重装；帖内共识冲突已调和）
社区规则：r/BuildingAutomation 无 AI/自推禁令（COMMUNITY_RULES.md 已登记）；零链接、零产品。

## 回复全文（定版候选）
One detail from the install guide that decides how you do this: the reset button is timed. Hold it 5 seconds and it just reboots. 10 seconds resets the Ethernet and Wi-Fi IP settings only. 20 seconds is the full factory reset. Accounts go back to defaults, and the manual says the controller license gets cleared too. It actually tells you to back the license up through the web interface before a 20-second hold and reinstall it afterwards.

That is probably why you are hearing both stories in this thread. The entitlement follows the hardware, but the installed license file does not survive the long hold.

Your problem is the order. You have no login, so you cannot do the backup step. I would pull the serial and host ID off the label and get a replacement license sorted with support first, then do the 20-second hold. Reset first and you are asking them to rescue a wiped controller instead of just reissuing a file.

One more small thing: the HTTPS certificate regenerates after the reset, so a browser that connected before will complain until the old cert is cleared.

## deai 自检留痕
- [x] Honest caveat 类标签逐项勾：无 Honest limits/caveat、无「先否定再肯定」开场、无排比三连、无金句收尾、无 em-dash 链（全文 0 个 em-dash）。
- [x] 事实全出自 DISTECH_FACTS 已核项；2017 老固件适用性以「install guide」限定，不冒充全版本通则；未写未核项（默认口令、EC-gfxProgram 授权、Modbus 细节）。
- [x] 真人感自评：像现场人补一个手册细节＋给顺序建议，短、具体、无产品无链接；帖内有人讥 AI 谨慎文风，本稿靠具体数字（三档秒数）与顺序逻辑立，不用泛泛提醒。
