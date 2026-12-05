# 首帖稿 — r/PracticalIoT（B 档泛题开张，源自本仓自有指南 docs/byte-order-trap.md 改写）

状态：成稿待发。拟发窗口：2026-12-06～12-07（社区种子帖）。
口径：自有材料改写，非搬运；结尾不带货，只带社区讨论钩子。

---

**Title:** The meter was fine. The value was 3.2e-18. (A byte-order field note)

**Body:**

New meter on a Modbus network, reads perfectly on the manufacturer's test software. In the SCADA it shows 3.2e-18, then -1.7e19, then something that looks like a date in the year 2087.

Nothing is broken. The 32-bit float is arriving in the wrong word/byte order, and there are four common ways vendors arrange it:

- ABCD — big-endian, the textbook order
- CDAB — word-swapped, very common on power meters
- BADC — byte-swapped within each word
- DCBA — little-endian, full reverse

The nasty part: with the wrong order you rarely get an obvious error. You get a *plausible-looking wrong number* roughly one time in ten (small values, values near 1.0), and garbage the rest of the time. That's why these get commissioned as "working" and explode later.

Field method that saves me an hour of guessing:

1. Make the device measure something you know — a stable voltage, a fixed test current, a tank level you can read off the sight glass.
2. Read the two raw registers as hex.
3. Try the four orders on paper against the known value. One of them matches exactly. That's your order, and it goes in the commissioning sheet, in writing, because the next person (probably you, in 8 months, at 2 a.m.) will not remember.

Same family of traps: the register address is off by one (0-based vs 1-based in the manual), which reads the *neighbouring* value — that one doesn't give garbage, it gives you the wrong measurement entirely, and it can pass a casual check.

What's the worst "plausible wrong number" you've seen get commissioned? Mine was a flow total that was actually the device temperature, and it survived three weeks.
