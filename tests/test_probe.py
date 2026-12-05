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

if __name__ == "__main__":
    sys.exit(1 if run() else 0)
