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
    manifest = {"tool": "iot-probe", "version": "0.3", "read_only": True,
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

# ---------- Modbus RTU framing (v0.3, transport-agnostic) ----------

def crc16_modbus(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc

def build_rtu_request(unit, fc, addr, count):
    if fc not in (0x03, 0x04):
        raise ModbusError("read-only tool: only FC03/FC04 allowed")
    body = struct.pack(">BBHH", unit, fc, addr, count)
    return body + struct.pack("<H", crc16_modbus(body))

def parse_rtu_response(frame, expect_unit=None, expect_fc=None):
    if len(frame) < 5:
        raise ModbusError("rtu frame too short")
    body, got_crc = frame[:-2], struct.unpack("<H", frame[-2:])[0]
    if crc16_modbus(body) != got_crc:
        raise ModbusError("rtu CRC mismatch")
    unit, fc = body[0], body[1]
    if expect_unit is not None and unit != expect_unit:
        raise ModbusError("rtu unit mismatch")
    if fc & 0x80:
        raise ModbusError(f"modbus exception code {body[2]}")
    if expect_fc is not None and fc != expect_fc:
        raise ModbusError("rtu function mismatch")
    n = body[2]
    data = body[3:3 + n]
    return list(struct.unpack(">" + "H" * (len(data) // 2), data))

class ModbusRTUoverTCP:
    """RTU framing over a TCP socket (serial-device-server gateways)."""
    def __init__(self, host, port, timeout=2.0):
        self.host, self.port, self.timeout = host, port, timeout
    def read_holding(self, unit, addr, count):
        return self._read(unit, 0x03, addr, count)
    def read_input(self, unit, addr, count):
        return self._read(unit, 0x04, addr, count)
    def _read(self, unit, fc, addr, count):
        req = build_rtu_request(unit, fc, addr, count)
        with socket.create_connection((self.host, self.port), timeout=self.timeout) as s:
            s.settimeout(self.timeout)
            s.sendall(req)
            head = self._recv_exact(s, 3)          # unit, fc, bytecount / exc
            if head[1] & 0x80:
                tail = self._recv_exact(s, 2)
                return parse_rtu_response(head + b"\x00" + tail, unit, fc)
            n = head[2]
            rest = self._recv_exact(s, n + 2)       # data + crc
            return parse_rtu_response(head + rest, unit, fc)
    @staticmethod
    def _recv_exact(s, n):
        buf = b""
        while len(buf) < n:
            c = s.recv(n - len(buf))
            if not c:
                raise ModbusError("connection closed early")
            buf += c
        return buf

class SimRTUServer(threading.Thread):
    """RTU-over-TCP simulator sharing the demo register bank (unit,fc,addr)."""
    def __init__(self, bank, port=0):
        super().__init__(daemon=True)
        self.bank = bank
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", port)); self.sock.listen(5)
        self.port = self.sock.getsockname()[1]
    def run(self):
        while True:
            try: conn, _ = self.sock.accept()
            except OSError: return
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()
    def _handle(self, conn):
        with conn:
            conn.settimeout(5)
            try:
                req = b""
                while len(req) < 8:
                    c = conn.recv(8 - len(req))
                    if not c: return
                    req += c
                unit, fc, addr, count = struct.unpack(">BBHH", req[:6])
                vals, err = [], None
                for i in range(count):
                    k = (unit, fc, addr + i)
                    if k not in self.bank: err = 0x02; break
                    vals.append(self.bank[k])
                if err:
                    body = bytes([unit, fc | 0x80, err])
                else:
                    data = struct.pack(">" + "H" * len(vals), *vals)
                    body = bytes([unit, fc, len(data)]) + data
                conn.sendall(body + struct.pack("<H", crc16_modbus(body)))
            except Exception:
                return
    def stop(self):
        self.sock.close()

# ---------- BACnet ReadProperty (v0.3, single property, read-only) ----------

def build_read_property(obj_type, instance, prop_id):
    oid = (obj_type << 22) | (instance & 0x3FFFFF)
    apdu = bytes([0x00, 0x05, 0x0C])                      # confirmed req, max seg/apdu, invoke 0x0C? invoke id below
    apdu = bytes([0x00, 0x05, 0x01, 0x0C])                # invoke id 0x01, service 0x0C ReadProperty
    apdu += bytes([0x0C]) + struct.pack(">I", oid)        # ctx 0: object id
    body = _bacnet_uint(prop_id)
    apdu += bytes([0x19]) + body if False else bytes([(1 << 4) | 0x08 | len(body)]) + body  # ctx 1: property id
    npdu = bytes([0x01, 0x04])
    bvlc = bytes([0x81, 0x0A]) + struct.pack(">H", 4 + len(npdu) + len(apdu))
    return bvlc + npdu + apdu

def parse_read_property_ack(data):
    """Extract the returned value bytes from a ReadProperty ACK.
    Returns dict with raw value hex and best-effort decoded number."""
    try:
        i = data.find(b"\x30\x0c")                        # ACK pdu type 0x30, service 0x0C
        if i < 0: return None
        apdu = data[i:]
        # opening tag 0x3E, then application-tagged value, closing 0x3F
        s = apdu.find(b"\x3e"); e = apdu.find(b"\x3f", s)
        if s < 0 or e < 0: return None
        val = apdu[s + 1:e]
        if not val: return None
        tag, ln = val[0], val[0] & 0x07
        out = {"raw": val.hex()}
        if tag >> 4 == 2:                                  # unsigned int
            out["value"] = int.from_bytes(val[1:1 + ln], "big")
        elif tag >> 4 == 4 and ln == 4:                    # real
            out["value"] = struct.unpack(">f", val[1:5])[0]
        elif tag >> 4 == 9 and ln == 2:                    # enumerated
            out["value"] = int.from_bytes(val[1:3], "big")
        return out
    except Exception:
        return None
