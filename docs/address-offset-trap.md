# 40001 or 40000? The Modbus address-offset trap

Datasheets print register numbers in "human" notation (40001 = first
holding register). The wire protocol uses zero-based addresses (0 =
first holding register). Half the devices on the market expect you to
subtract 1 from the printed number; the other half already did it for
you in the manual. Vendor guides openly warn about this: "to read
register 40001, use address 40000" is a real sentence in real manuals,
and the parity/offset family of mistakes is a top cause of timeouts
that look like wiring faults.

Symptoms of an off-by-one: every value is shifted by one register -
plausible-looking numbers that are all subtly wrong, or an illegal
address exception on the last point of a block.

**Field procedure:** probe the same logical point at address N and
N+1 (and N-1 if the device allows it) and compare which alignment
produces a coherent point list. `iot-probe probe` tries the offsets
for you and shows both rows side by side.

Related: [the byte-order trap](byte-order-trap.md).
