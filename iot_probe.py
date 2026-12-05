#!/usr/bin/env python3
"""iot-probe v0.1 - read-only Modbus TCP field probe (prototype).

One job: scan a Modbus TCP device, auto-try byte order / word swap /
address-offset interpretations, and export a point table (CSV).
Read-only by design: only function codes 0x03 / 0x04 are ever sent.
No writes. Ever. Stdlib only.
"""
import argparse, csv, json, socket, struct, sys, threading, time

# ---------- Modbus TCP client (read-only) ----------

class ModbusError(Exception):
    pass

class ModbusTCP:
    def __init__(self, host, port=502, timeout=2.0):
        self.host, self.port, self.timeout = host, port, timeout
        self._tid = 0

    def _read(self, unit, fc, addr, count):
        if fc not in (0x03, 0x04):
            raise ModbusError("read-only tool: only FC03/FC04 allowed")
        self._tid = (self._tid + 1) & 0xFFFF
        pdu = struct.pack(">BHH", fc, addr, count)
        mbap = struct.pack(">HHHB", self._tid, 0, len(pdu) + 1, unit)
        with socket.create_connection((self.host, self.port), timeout=self.timeout) as s:
            s.settimeout(self.timeout)
            s.sendall(mbap + pdu)
            head = self._recv_exact(s, 7)
            tid, _proto, length, _unit = struct.unpack(">HHHB", head)
            body = self._recv_exact(s, length - 1)
        if body[0] & 0x80:
            raise ModbusError(f"modbus exception code {body[1]}")
        if body[0] != fc:
            raise ModbusError(f"unexpected function code {body[0]}")
        n = body[1]
        data = body[2:2 + n]
        return list(struct.unpack(">" + "H" * (len(data) // 2), data))

    @staticmethod
    def _recv_exact(s, n):
        buf = b""
        while len(buf) < n:
            chunk = s.recv(n - len(buf))
            if not chunk:
                raise ModbusError("connection closed early")
            buf += chunk
        return buf

    def read_holding(self, unit, addr, count):
        return self._read(unit, 0x03, addr, count)

    def read_input(self, unit, addr, count):
        return self._read(unit, 0x04, addr, count)

# ---------- Decoding: the byte-order / word-swap jungle ----------

ORDERS = ["ABCD", "BADC", "CDAB", "DCBA"]

def _permute(regs, order):
    """Two 16-bit registers -> 4 bytes permuted by named order."""
    b = struct.pack(">HH", regs[0], regs[1])  # A B C D
    idx = {"A": 0, "B": 1, "C": 2, "D": 3}
    return bytes(b[idx[ch]] for ch in order)

def interpretations(regs):
    """All plausible readings of 1 or 2 registers."""
    out = {}
    if len(regs) == 1:
        v = regs[0]
        out["uint16"] = v
        out["int16"] = v - 0x10000 if v >= 0x8000 else v
        return out
    for order in ORDERS:
        raw = _permute(regs, order)
        out[f"uint32[{order}]"] = struct.unpack(">I", raw)[0]
        out[f"int32[{order}]"] = struct.unpack(">i", raw)[0]
        out[f"float32[{order}]"] = struct.unpack(">f", raw)[0]
    return out

def plausible_float(v):
    return v == v and abs(v) not in (float("inf"),) and 1e-6 <= abs(v) <= 1e7

def score_float(v):
    """Rank a float interpretation. Higher = more likely a real physical value.

    Priors: most field sensors report in -50..250 (temp, %RH, kPa-ish ranges),
    values with a short decimal expansion beat arbitrary bit noise, and
    absurd magnitudes lose. Deterministic, no device-specific tables.
    """
    if v != v or abs(v) == float("inf"):
        return -100
    a = abs(v)
    if a == 0:
        return -5                   # all-zero bits are padding, not a reading
    s = 0
    if 1e-3 <= a <= 1e3:
        s += 3
    elif a <= 1e5:
        s += 1
    if -50 <= v <= 250:
        s += 2                      # common physical sensor band
    if round(v, 3) == v:
        s += 1                      # short decimal: likely a real reading
    if a > 1e6:
        s -= 3
    return s

def best_floats(regs, top=2):
    interps = interpretations(regs)
    scored = [(score_float(v), k, v) for k, v in interps.items()
              if k.startswith("float32")]
    scored.sort(reverse=True)
    return [{"order": k, "value": round(v, 6), "score": s}
            for s, k, v in scored[:top] if s > 0]

def probe_registers(client, unit, addr, fc=0x03, offsets=(0, 1)):
    """Read the same logical point at addr and addr+offset, decode everything.

    Returns rows: dicts with address tried, raw registers, and the float
    interpretation (if any) that looks physically plausible.
    """
    read = client.read_holding if fc == 0x03 else client.read_input
    rows = []
    for off in offsets:
        a = addr + off
        if a < 0:
            continue
        try:
            regs = read(unit, a, 2)
        except Exception as e:
            rows.append({"address": a, "error": str(e)})
            continue
        interps = interpretations(regs)
        ranked = best_floats(regs)
        rows.append({"address": a, "registers": regs,
                     "interpretations": {k: (round(v, 6) if isinstance(v, float) else v)
                                         for k, v in interps.items()},
                     "plausible_floats": {r["order"]: r["value"] for r in ranked},
                     "best_guess": ranked[0] if ranked else None})
    return rows

def export_bundle(path, payload):
    """One-click diagnostics bundle: everything a senior needs to debug
    a junior's site visit, in one zip. JSON only, no proprietary format."""
    import zipfile
    manifest = {"tool": "iot-probe", "version": "0.2", "read_only": True,
                "exported_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.writestr("probe.json", json.dumps(payload, indent=2, default=str))
    return path

# ---------- BACnet/IP: Who-Is discovery + I-Am parsing (read-only) ----------

def build_whois(low=None, high=None):
    """BACnet Who-Is APDU (unconfirmed service 0x08), BVLL+NPDU wrapped."""
    apdu = bytes([0x10, 0x08])
    if low is not None and high is not None:
        apdu += bytes([0x09, 0x00]) + _bacnet_uint(low)   # tag 0: low limit
        apdu += bytes([0x19, 0x00]) + _bacnet_uint(high)  # tag 1: high limit
        # note: context tags simplified below in _bacnet_range
        apdu = bytes([0x10, 0x08]) + _bacnet_range(0, low) + _bacnet_range(1, high)
    npdu = bytes([0x01, 0x20])
    bvlc = bytes([0x81, 0x0B]) + struct.pack(">H", 4 + len(npdu) + len(apdu))
    return bvlc + npdu + apdu

def _bacnet_uint(v):
    if v < 0x100:
        return bytes([v])
    if v < 0x10000:
        return struct.pack(">H", v)
    return struct.pack(">I", v)

def _bacnet_range(tag, v):
    body = _bacnet_uint(v)
    return bytes([(tag << 4) | 0x08 | len(body)]) + body

def parse_i_am(data):
    """Parse a BACnet I-Am (unconfirmed service 0x00). Returns dict or None."""
    try:
        # strip BVLL (4 bytes) + NPDU (variable: find APDU start 0x10 0x00)
        i = data.find(b"\x10\x00")
        if i < 0:
            return None
        apdu = data[i + 2:]
        # object identifier: application tag 12 (0xC4), 4 bytes
        if apdu[0] != 0xC4:
            return None
        oid = struct.unpack(">I", apdu[1:5])[0]
        device_id = oid & 0x3FFFFF
        rest = apdu[5:]
        max_apdu, off = _read_unsigned(rest)
        seg_byte = rest[off + 1]              # enumerated tag byte, then value
        vendor, _ = _read_unsigned(rest[off + 2:])
        return {"device_id": device_id, "max_apdu": max_apdu,
                "segmentation": seg_byte, "vendor_id": vendor}
    except Exception:
        return None

def _read_unsigned(buf):
    tag = buf[0]
    length = tag & 0x07
    v = int.from_bytes(buf[1:1 + length], "big")
    return v, 1 + length

def bacnet_discover(port=47808, wait=3.0, bind=""):
    """Broadcast Who-Is, collect I-Am responses. Read-only discovery."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind, port))
    sock.settimeout(wait)
    sock.sendto(build_whois(), ("255.255.255.255", port))
    found = []
    try:
        while True:
            data, _addr = sock.recvfrom(2048)
            dev = parse_i_am(data)
            if dev:
                found.append(dev)
    except socket.timeout:
        pass
    finally:
        sock.close()
    return found

def scan_units(client, units, addr=0):
    found = []
    for u in units:
        try:
            regs = client.read_holding(u, addr, 1)
            found.append({"unit": u, "register_0": regs[0]})
        except Exception:
            pass
    return found

# ---------- Built-in simulator (demo + tests, no hardware needed) ----------

class SimServer(threading.Thread):
    """Minimal Modbus TCP server serving a fixed register bank."""
    def __init__(self, bank, port=0):
        super().__init__(daemon=True)
        self.bank = bank  # {(unit, fc, addr): value}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", port))
        self.sock.listen(5)
        self.port = self.sock.getsockname()[1]

    def run(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()

    def _handle(self, conn):
        with conn:
            conn.settimeout(5)
            try:
                head = b""
                while len(head) < 7:
                    c = conn.recv(7 - len(head))
                    if not c:
                        return
                    head += c
                tid, _p, length, unit = struct.unpack(">HHHB", head)
                body = b""
                while len(body) < length - 1:
                    c = conn.recv(length - 1 - len(body))
                    if not c:
                        return
                    body += c
                fc, addr, count = struct.unpack(">BHH", body[:5])
                vals, err = [], None
                for i in range(count):
                    key = (unit, fc, addr + i)
                    if key not in self.bank:
                        err = 0x02  # illegal data address
                        break
                    vals.append(self.bank[key])
                if err:
                    resp_pdu = bytes([fc | 0x80, err])
                else:
                    data = struct.pack(">" + "H" * len(vals), *vals)
                    resp_pdu = bytes([fc, len(data)]) + data
                resp = struct.pack(">HHHB", tid, 0, len(resp_pdu) + 1, unit) + resp_pdu
                conn.sendall(resp)
            except Exception:
                return

    def stop(self):
        self.sock.close()

def demo_bank():
    """A deliberately annoying demo device, unit 1:
    reg0      : uint16 temperature x10 = 245  (24.5 C)
    reg1-2    : float32 24.5 stored word-swapped (CDAB)
    reg3-4    : uint32 counter 123456 (ABCD)
    reg10     : uint16 humidity = 60
    """
    bank = {}
    bank[(1, 3, 0)] = 245
    raw = struct.pack(">f", 24.5)            # AB CD
    hi, lo = struct.unpack(">HH", raw)
    bank[(1, 3, 1)] = lo                      # word swap: CDAB on the wire
    bank[(1, 3, 2)] = hi
    c = struct.pack(">I", 123456)
    hi, lo = struct.unpack(">HH", c)
    bank[(1, 3, 3)] = hi
    bank[(1, 3, 4)] = lo
    bank[(1, 3, 10)] = 60
    return bank

# ---------- CLI ----------

def cmd_serve(args):
    srv = SimServer(demo_bank(), port=args.port)
    srv.start()
    print(f"demo device on 127.0.0.1:{srv.port} (unit 1). Ctrl-C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        srv.stop()

def cmd_scan(args):
    client = ModbusTCP(args.host, args.port, timeout=args.timeout)
    units = [int(x) for x in args.units.split(",")]
    print(json.dumps(scan_units(client, units), indent=2))

def cmd_probe(args):
    client = ModbusTCP(args.host, args.port, timeout=args.timeout)
    rows = probe_registers(client, args.unit, args.address, fc=args.fc)
    print(json.dumps(rows, indent=2))
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["address", "raw_registers", "plausible_floats"])
            for r in rows:
                w.writerow([r.get("address"), r.get("registers", ""),
                            json.dumps(r.get("plausible_floats", {}))])
        print(f"point table -> {args.csv}")
    if args.bundle:
        export_bundle(args.bundle, {"host": args.host, "unit": args.unit, "rows": rows})
        print(f"diagnostics bundle -> {args.bundle}")

def cmd_discover(args):
    print(json.dumps(bacnet_discover(wait=args.wait), indent=2))

def main():
    p = argparse.ArgumentParser(prog="iot-probe",
                                description="Read-only Modbus TCP probe (FC03/FC04 only)")
    sub = p.add_subparsers(required=True)
    s = sub.add_parser("serve"); s.add_argument("--port", type=int, default=1502)
    s.set_defaults(fn=cmd_serve)
    s = sub.add_parser("scan")
    s.add_argument("--host", required=True); s.add_argument("--port", type=int, default=502)
    s.add_argument("--units", default="1,2,3,4,5"); s.add_argument("--timeout", type=float, default=1.0)
    s.set_defaults(fn=cmd_scan)
    s = sub.add_parser("probe")
    s.add_argument("--host", required=True); s.add_argument("--port", type=int, default=502)
    s.add_argument("--unit", type=int, default=1); s.add_argument("--address", type=int, required=True)
    s.add_argument("--fc", type=int, default=3, choices=[3, 4])
    s.add_argument("--csv"); s.add_argument("--bundle")
    s.add_argument("--timeout", type=float, default=2.0)
    s.set_defaults(fn=cmd_probe)
    s = sub.add_parser("discover", help="BACnet/IP Who-Is discovery (read-only)")
    s.add_argument("--wait", type=float, default=3.0)
    s.set_defaults(fn=cmd_discover)
    args = p.parse_args()
    args.fn(args)

if __name__ == "__main__":
    main()
