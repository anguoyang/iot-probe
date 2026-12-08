# iot-probe (prototype v0.3)

Read-only Modbus TCP/RTU field probe with BACnet/IP discovery. Scans units, reads registers (FC03/FC04
only — writes are refused in code), auto-tries all byte-order / word-swap
interpretations of 32-bit values, flags physically plausible floats, and
exports a point table to CSV. Pure Python stdlib, no dependencies.

## Download

**[⬇ iot-probe-v0.3.zip](https://github.com/anguoyang/iot-probe/releases/download/v0.3/iot-probe-v0.3.zip)** — unzip and run, nothing to install (Python 3.8+). Release notes: [v0.3](https://github.com/anguoyang/iot-probe/releases/tag/v0.3).

## Run the demo (no hardware)

    python3 iot_probe.py serve --port 1502        # built-in demo device, unit 1
    python3 iot_probe.py scan  --host 127.0.0.1 --port 1502 --units 1,2,3
    python3 iot_probe.py probe --host 127.0.0.1 --port 1502 --unit 1 --address 1 --csv points.csv

The demo device is deliberately annoying: a float32 stored word-swapped
(CDAB), a plain uint16 x10, a uint32 counter. The probe recovers 24.5
under `float32[CDAB]` without being told the order.

## Test

    python3 tests/test_probe.py     # 24 checks against the built-in simulators

## Scope / honest limits (v0.1)

- Modbus TCP + RTU-over-TCP (serial servers) with CRC checks; BACnet/IP Who-Is discovery and ReadProperty parsing. No native serial port yet, no MS/TP.
- Plausibility filter is crude (range check): -772.0 can pass as
  "plausible". Ranking interpretations needs sensor-range priors.
- Verified only against the built-in simulator. Zero real devices so far —
  that is exactly what the validation stage is for.

## Field testers wanted (free Pro seat)

This tool has only met simulators so far. If you run it against a real
device and file a field report (issue template included), and we can
reproduce your case, you get a **free Pro seat** when Pro ships
(planned: BACnet point export to EDE / Niagara-ready CSV, bulk point-list
checking, $149 one-time). Wrong results are the most valuable reports -
attach the diagnostics bundle (`probe --bundle diag.zip`).

## Field guides

- [The byte-order trap](docs/byte-order-trap.md) - why your float is garbage, and the 4 orders explained
- [The address-offset trap](docs/address-offset-trap.md) - 40001 vs 40000, the off-by-one that looks like a wiring fault

## Why free?

The probe is the free layer. The paid layer is a Gumroad pack for
working SIs: the dual-protocol workbench, engineering-format exports,
and a library of verified point tables. No subscription, no per-point
fees, no cloud account.
