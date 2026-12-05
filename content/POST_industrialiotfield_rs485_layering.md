# 首帖稿 — r/IndustrialIoTField（A 档第 1 篇）

状态：成稿待发。拟发窗口：2026-12-06～12-07（社区种子帖，先于 12-08 外部首发帖）。
口径：原创，方法论来自自家定层经验；不冒充具体客户案例；工具只在结尾轻带一句。

---

**Title:** RS-485 link that works "most of the time" — the layering order that finally finds it

**Body:**

Every controls tech has lived this one. The RS-485 bus works. Then it doesn't. A couple of reads time out, values freeze for a minute, then everything is fine again — and because it recovers on its own, nobody can reproduce it while standing in front of the cabinet.

After chasing a few of these, I stopped swapping parts and started working a fixed order. The rule: never touch layer N+1 until layer N is proven clean.

**Layer 1 — Physical, measured, not eyeballed**
- Power off, measure resistance across A/B at the master end. Both ends terminated (120Ω each) reads ~60Ω. Reading ~120Ω means one terminator is missing or the far end isn't connected the way the drawing says. Reading near 0 means a short or a third terminator somewhere.
- Termination belongs at the two physical ends of the trunk — not at the master "because that's where the panel is" if the master sits mid-run.
- Bias/fail-safe: an idle bus shouldn't float. If your master doesn't provide bias, a floating bus picks up noise and you'll get phantom framing errors that look like protocol problems.
- Stub lengths: drops off the trunk should be short. A 10 m stub to a forgotten junction box is an antenna and a reflection source.
- Shield: grounded at one end. Both ends grounded on a long run between buildings is a ground loop waiting for a thunderstorm or a VFD start.

**Layer 2 — Parameters**
Baud, parity, stop bits — on *every* device, read back from the device, not from the spreadsheet. The spreadsheet lies; commissioning laptops get swapped. A single device at the wrong parity usually still answers sometimes, which is exactly the "works most of the time" symptom.

**Layer 3 — Protocol behaviour**
- One dead or babbling slave can poison the whole poll cycle. If the master walks the bus sequentially with a long timeout, one dead unit at address 7 makes addresses 8–30 look "intermittent."
- Test by polling devices one at a time with everything else's polling paused. If each device is rock solid alone, your problem is interaction: timeout stacking, retry storms, or two masters (it happens — a leftover HMI page polling the same slaves).
- Log timestamps. "It drops sometimes" becomes diagnosable the moment you can see drops correlate with a compressor start, a shift change, or a specific slave's timeout.

**Layer 4 — Everything else**
Only after 1–3 are clean do I look at firmware bugs, register map errors, or "the device is just flaky."

The uncomfortable truth from my own jobs: most intermittent RS-485 faults are layer 1, and most of the rest are one sick slave dragging the bus — not the protocol, not the software, not the new device everyone is blaming.

I got tired of doing the layer-3 polling checks by hand, so I built a small read-only scanner that polls devices individually, logs timeouts per slave, and tries the usual byte-order/offset combinations on reads. It's free on GitHub (search iot-probe) if it's useful; mostly I'd like to hear how other people order their layering — what's your step one?
