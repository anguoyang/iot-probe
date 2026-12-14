# Node-RED 论坛 Nibe 回复稿（待两签）

目标帖：https://discourse.nodered.org/t/node-red-contrib-nibetcp/102254 （supfimpen，Nibe 热泵 Modbus TCP 连不上、Address 栏不会填）

执行方自查方法（2026-12-14）：用 browser.open 读全帖 5 条发言原文（楼主问 placeholder、Marcus 答换 IP、krambriw 注明包只测过 S1155 等机型、末楼指出 S 系列 Modbus TCP 默认关闭＋固件 IP 白名单并问机型）。我方稿不复述已有答案，只补「先在 Node-RED 之外测 502 端口连通」这一步；未自创任何 Nibe 菜单编号（7.5.9 是帖内他人所述，我稿只以「mentioned above」指代 IP 白名单）；nc 命令为通用 TCP 诊断常识。无产品、无链接。

社区规则核对：Node-RED 论坛准则 2026-12-09 已核（见 POST_nodered_v03 送签附带），纯帮忙回复不撞规则。

定版回复（英文，待两签）：

> Before fighting the node config, test the socket on its own. From the machine that runs Node-RED:
>
> `nc -vz <pump-ip> 502`
>
> If that fails, nothing in Node-RED can connect either, and the cause sits on the pump side: Modbus TCP not switched on yet, the firmware IP restriction mentioned above not listing your Node-RED box, or the pump not actually being on that IP. That last one is worth checking in the pump's own network menu instead of trusting the router's device list.
>
> If the socket connects but reads still fail inside the node, you're past the connection problem and into register/unit-id territory, which is a much smaller haystack.
>
> Which model is it, by the way? Like the reply above says, that decides whether native Modbus TCP exists at all.

过闸：2026-12-14 通过（强 0、弱 0）。监督签待齐；论坛登录完成、两签齐即发。
监督签：2026-12-14 已签（异法检查：磁盘定版与送签引用逐字对照一致、诊断逻辑单独验证成立）。两签齐，只等论坛登录。
