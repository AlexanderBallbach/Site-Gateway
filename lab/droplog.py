"""Prints packets the gateway dropped (nftables log group 5, IPv4 fields)."""
import socket, struct, time
def attr(t, d): return struct.pack("=HH", 4 + len(d), t) + d + b"\0" * (-len(d) % 4)
def cfg(family, group, a):
    b = struct.pack("=BB", family, 0) + struct.pack("!H", group) + a
    s.send(struct.pack("=IHHII", 16 + len(b), 4 << 8 | 1, 5, 1, 0) + b)
    err = struct.unpack_from("=i", s.recv(65536), 16)[0]
    if err: raise OSError(-err, "nflog setup failed")
s = socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, 12)
s.bind((0, 0))
cfg(socket.AF_UNSPEC, 5, attr(1, b"\x01"))                    # bind to group 5
cfg(socket.AF_UNSPEC, 5, attr(2, struct.pack("!IBB", 128, 2, 0)))  # copy headers
print("listening", flush=True)
while True:
    buf, off = s.recv(65536), 0
    while off + 16 <= len(buf):
        n, typ = struct.unpack_from("=IH", buf, off)
        if n < 16: break
        if typ == 4 << 8:
            p, end, at = off + 20, off + n, {}
            while p + 4 <= end:
                l, t = struct.unpack_from("=HH", buf, p)
                if l < 4: break
                at[t & 0x3FFF] = buf[p + 4:p + l]; p += (l + 3) & ~3
            ip = at.get(9, b""); pre = at.get(10, b"").rstrip(b"\0").decode().strip()
            if len(ip) >= 20 and ip[0] >> 4 == 4:
                h = (ip[0] & 15) * 4
                port = struct.unpack_from("!H", ip, h + 2)[0] if ip[9] in (6, 17) and len(ip) >= h + 4 else "-"
                print(time.strftime("%H:%M:%SZ", time.gmtime()), pre, "src", socket.inet_ntoa(ip[12:16]),
                      "dst", socket.inet_ntoa(ip[16:20]), "proto", ip[9], "dport", port, flush=True)
        off += (n + 3) & ~3
