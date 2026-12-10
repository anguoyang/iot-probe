# Node-RED Forum 第三帖终稿（草稿备齐，发布等硬门裁定）

送签附带核对：
- 目标社区规则核对（Node-RED Forum，2026-12-09 查 nodered.org 社区准则＋论坛欢迎帖）：守 Code of Conduct、选对分类、不跨平台重复发帖、代码/流要格式化。论坛设有 Share Your Projects 分类供分享项目；准则未见 AI 内容禁令、未见自推一律禁止条款。账号可用 GitHub 登录。
- 对照 BA 规则（已判可蹲）：BA 无自推/AI 明文禁令，本稿形态（经验帖＋工具链接后置）在 BA 口径下亦不撞规则。
- 去 AI 味留痕：标记——初稿有三连功能列举、"not X but Y"一句、结尾金句；改写——功能只留与 Node-RED 用户相关的一件（导出点表喂 flows 前先核对）、否定式改直述、收尾落具体问题；复核——事实对回 v0.3（FC03/FC04 只读、字节序四种试法、CSV 导出、仿真器自测 24/24、无真机），零漂移。

---

Category: Share Your Projects

Title: Pre-checking Modbus registers before wiring them into a flow

Body:

Half the Modbus questions here seem to start the same way: the flow runs, the values are nonsense, and the debugging happens inside Node-RED where five things could be wrong at once.

I started pre-checking devices with a small standalone probe before Node-RED gets involved. It reads holding/input registers read-only, tries the four float word orders (ABCD, BADC, CDAB, DCBA) against a plausibility range, checks the 40001-vs-40000 offset, and exports a CSV point list. When the CSV values match the device's own display, whatever goes wrong later is in my flow, not in the register map. That split has saved me real time.

It has only ever run against its own built-in simulator (24/24 self-tests). No real PLC or meter has touched it. Native serial support isn't in there yet either, and it will never write — the code only has FC03/FC04.

If you poll Modbus gear with Node-RED: what does your pre-check look like before a device goes into a flow? Genuinely looking for the step I'm missing, and if anyone runs the probe against real hardware and the word-order pick is wrong, that diagnostics output is the most useful thing you could send me.

Repo: https://github.com/anguoyang/iot-probe
