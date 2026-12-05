# iot-probe (prototype v0.3)

Read-only Modbus TCP field probe. Scans units, reads registers (FC03/FC04
only — writes are refused in code), auto-tries all byte-order / word-swap
interpretations of 32-bit values, flags physically plausible floats, and
exports a point table to CSV. Pure Python stdlib, no dependencies.

## Run the demo (no hardware)

    python3 iot_probe.py serve --port 1502        # built-in demo device, unit 1
    python3 iot_probe.py scan  --host 127.0.0.1 --port 1502 --units 1,2,3
    python3 iot_probe.py probe --host 127.0.0.1 --port 1502 --unit 1 --address 1 --csv points.csv

The demo device is deliberately annoying: a float32 stored word-swapped
(CDAB), a plain uint16 x10, a uint32 counter. The probe recovers 24.5
under `float32[CDAB]` without being told the order.

## Test

    python3 tests/test_probe.py     # 9 checks against the built-in simulator

## Scope / honest limits (v0.1)

- Modbus TCP + RTU-over-TCP (serial servers) with CRC checks; BACnet/IP Who-Is discovery and ReadProperty parsing. No native serial port yet, no MS/TP.
- Plausibility filter is crude (range check): -772.0 can pass as
  "plausible". Ranking interpretations needs sensor-range priors.
- Verified only against the built-in simulator. Zero real devices so far —
  that is exactly what the validation stage is for.
