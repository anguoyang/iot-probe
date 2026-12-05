# 种子帖稿 — r/IndustrialIoTField 第 2 篇（源自本仓自有指南 docs/address-offset-trap.md 扩写）

状态：2026-12-06 随种子帖批次发布（链接以发布回报为准）。

---

**Title:** 40001 or 40000? The off-by-one that makes every value plausible and wrong

**Body:**

Datasheets print register numbers in "human" notation: 40001 is the first holding register. The wire protocol uses zero-based addresses: 0 is the first holding register. Half the devices on the market expect you to subtract 1 from the printed number. The other half already did it for you in the manual — and the manual doesn't always tell you which half you're holding.

Symptoms of an off-by-one are nastier than a dead link:
- Every value is shifted by one register: numbers that look plausible but are all subtly wrong. You are reading the neighbouring point, and neighbouring points are usually the same type of measurement.
- Or you get an illegal-address exception only on the last point of a block read, which sends you chasing the wrong end of the map.

The dangerous version passes commissioning. A temperature reads 24.1 — except that's the setpoint register next door, and the actual process value is one register over, unread. It gets found weeks later, by the customer.

Field procedure that settles it in two minutes:
1. Pick a point whose real value you know independently (sight glass, handheld meter, device display).
2. Read it at address N and at N+1.
3. Whichever alignment makes the known point correct AND its neighbours coherent (units, ranges, related values moving together) is the device's convention. Write it on the commissioning sheet: "this vendor's 40001 = wire address 40000", because the next visit is in 8 months and nobody remembers.

This is the second trap in the family — the first is byte order, where a float comes out as 3.2e-18. Both are cases of the same disease: the link is fine, the interpretation is wrong, and the values are just plausible enough to lie to you.

How do you document address conventions on your jobs — commissioning sheet, config backup, or tribal knowledge?
