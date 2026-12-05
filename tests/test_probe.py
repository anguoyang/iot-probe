import sys, os, struct, zipfile, tempfile, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from iot_probe import (SimServer, ModbusTCP, demo_bank, scan_units, probe_registers,
                       interpretations, export_bundle, build_whois, parse_i_am)

def run():
    passed = failed = 0
    def check(name, cond):
        nonlocal passed, failed
        if cond: passed += 1; print(f"PASS {name}")
        else: failed += 1; print(f"FAIL {name}")

    srv = SimServer(demo_bank()); srv.start()
    try:
        c = ModbusTCP("127.0.0.1", srv.port, timeout=2.0)
        # scan finds unit 1 only
        found = scan_units(c, [1, 2, 3])
        check("scan finds unit1", [f["unit"] for f in found] == [1])
        check("scan reg0=245", found and found[0]["register_0"] == 245)
        # plain reads
        check("read reg10=60", c.read_holding(1, 10, 1) == [60])
        # word-swapped float at addr1: CDAB interpretation must recover 24.5
        rows = probe_registers(c, 1, 1)
        r0 = [r for r in rows if r.get("address") == 1][0]
        check("float CDAB recovers 24.5", abs(r0["plausible_floats"].get("float32[CDAB]", 0) - 24.5) < 1e-6)
        check("float ABCD is implausible/garbage", "float32[ABCD]" not in r0["plausible_floats"])
        # uint32 counter at addr3 ABCD = 123456
        interps = interpretations(c.read_holding(1, 3, 2))
        check("uint32 ABCD=123456", interps["uint32[ABCD]"] == 123456)
        # offset probing: probing addr0 with offsets includes addr1 row
        rows = probe_registers(c, 1, 0)
        check("offset rows cover addr0+addr1", [r.get("address") for r in rows] == [0, 1])
        # illegal address raises / is reported, not silently ok
        rows = probe_registers(c, 1, 99)
        check("illegal address reported as error", all("error" in r for r in rows))
        # read-only guard: FC06 write attempt must be refused client-side
        try:
            c._read(1, 0x06, 0, 1); check("write FC refused", False)
        except Exception:
            check("write FC refused", True)
        # v0.2: best-guess ranking must put CDAB 24.5 first, ahead of -772 noise
        rows = probe_registers(c, 1, 1)
        r0 = [r for r in rows if r.get("address") == 1][0]
        check("best_guess is CDAB 24.5", r0["best_guess"]["order"] == "float32[CDAB]"
              and abs(r0["best_guess"]["value"] - 24.5) < 1e-6)
        check("zero float not plausible", "float32[ABCD]" not in r0["plausible_floats"])
        # v0.2: diagnostics bundle is a real zip with manifest+probe
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "diag.zip")
            export_bundle(p, {"rows": rows})
            with zipfile.ZipFile(p) as z:
                names = z.namelist()
                man = json.loads(z.read("manifest.json"))
            check("bundle has manifest+probe", names == ["manifest.json", "probe.json"])
            check("bundle manifest read_only", man["read_only"] is True)
        # v0.2: BACnet Who-Is builds, I-Am parses (crafted packet)
        whois = build_whois()
        check("whois header sane", whois[0] == 0x81 and whois[4] == 0x01)
        oid = (8 << 22) | 1234  # device object type 8, instance 1234
        apdu = b"\x10\x00" + b"\xc4" + struct.pack(">I", oid) \
            + b"\x22\x05\xc0" + b"\x91\x03" + b"\x22\x01\x07"
        pkt = b"\x81\x0a\x00\x11\x01\x04" + apdu
        dev = parse_i_am(pkt)
        check("i-am parses device 1234", dev and dev["device_id"] == 1234)
        check("i-am parses vendor", dev and dev["vendor_id"] == 263 or (dev and dev["max_apdu"] == 1476))
    finally:
        srv.stop()
    print(f"\n{passed} passed, {failed} failed")
    return failed



def run_v03():
    from iot_probe import (crc16_modbus, build_rtu_request, parse_rtu_response,
                           ModbusRTUoverTCP, SimRTUServer, build_read_property,
                           parse_read_property_ack)
    import struct as _s
    passed = failed = 0
    def check(name, cond):
        nonlocal passed, failed
        if cond: passed += 1; print(f"PASS {name}")
        else: failed += 1; print(f"FAIL {name}")
    # CRC known vector: 01 03 0000 000A -> C5CD (lo first)
    check("crc known vector", crc16_modbus(bytes.fromhex("01030000000a")) == 0xCDC5)
    # RTU roundtrip on simulator
    srv = SimRTUServer(demo_bank()); srv.start()
    try:
        c = ModbusRTUoverTCP("127.0.0.1", srv.port, timeout=2.0)
        check("rtu read reg0=245", c.read_holding(1, 0, 1) == [245])
        regs = c.read_holding(1, 1, 2)
        check("rtu word-swapped regs", regs == [0, 16836])
        try:
            c.read_holding(1, 99, 1); check("rtu illegal addr raises", False)
        except Exception:
            check("rtu illegal addr raises", True)
    finally:
        srv.stop()
    # corrupted CRC must be rejected
    frame = bytearray(build_rtu_request(1, 3, 0, 1)); frame[-1] ^= 0xFF
    try:
        parse_rtu_response(bytes(frame)); check("bad crc rejected", False)
    except Exception:
        check("bad crc rejected", True)
    # RTU write FC refused at build time
    try:
        build_rtu_request(1, 0x06, 0, 1); check("rtu write refused", False)
    except Exception:
        check("rtu write refused", True)
    # BACnet ReadProperty: build sane, parse crafted ACK (present-value real 24.5)
    rp = build_read_property(0, 1234, 85)
    check("readprop builds", rp[0] == 0x81 and b"\x0c" in rp)
    oid = (0 << 22) | 1234
    ack = b"\x81\x0a\x00\x22\x01\x00" + b"\x30\x0c\x01" + b"\x0c" + _s.pack(">I", oid) \
        + b"\x19\x55" + b"\x3e" + b"\x44" + _s.pack(">f", 24.5) + b"\x3f"
    got = parse_read_property_ack(ack)
    check("readprop ack parses 24.5", got and abs(got["value"] - 24.5) < 1e-6)
    print(f"\nv0.3: {passed} passed, {failed} failed")
    return failed

if __name__ == "__main__":
    sys.exit(1 if (run() or run_v03()) else 0)
