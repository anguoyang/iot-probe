# r/PLC 第二帖终稿（用户 2026-12-08 晚亲发）

去 AI 味：已按 deai_writing 过一遍（标记→改写→复核）。改掉的：原稿尾段「What it does NOT do」三连并列＋先否定式收尾、两处加粗标签、破折号密度；事实复核：功能项、24/24、FC03/FC04、无原生串口、无 MS/TP、Pro 为 planned，逐项对回 v0.3 事实，零漂移。

---

Title: Read-only Modbus scanner that tries every word order for you — needs real PLCs to break it

Body:

Commissioning a Modbus device usually goes fine until the values show up wrong in a way that still looks believable. Float reads 3.2e-18. Counter is off by exactly one register. Then it's twenty minutes of swapping word order in the HMI driver while the customer watches.

I wrote a small free probe to take that step out. Point it at the device: it scans unit IDs, reads the holding/input registers, tries ABCD, BADC, CDAB and DCBA on each float, and flags the interpretation that lands in a physically plausible range. It also checks the 40001-vs-40000 offset instead of letting you guess. Results export to CSV as a point list.

It only reads. The code has FC03 and FC04 and nothing else, so it can't write to a running PLC even by accident. Pure Python, no dependencies, Windows/Mac/Linux. Modbus TCP and RTU (CRC checked; RTU-over-TCP if your serial side sits behind a gateway). BACnet/IP Who-Is and a single-property ReadProperty are in there too. Bigger point-list exports (EDE, Niagara-ready formats) are what a paid Pro version would add, if anyone actually wants that.

The catch: I don't own the hardware. It's tested against a built-in simulator, 24/24 self-tests, and that's it. No native serial port support yet, no MS/TP. So the useful kind of reply here isn't "nice tool" — it's "ran it against a [device], your word-order pick was wrong, here's the diagnostics output." If that happens I'll fix the interpretation engine for that model first and post the fix back here.

Repo: https://github.com/anguoyang/iot-probe
