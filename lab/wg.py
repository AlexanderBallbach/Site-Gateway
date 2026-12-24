"""Sets the keys and peers of one WireGuard interface over netlink, so the lab
does not need the `wg` tool. Reads JSON on stdin and replaces all peers:
{"dev", "key", "port", "peers": [{"pub", "ips", "endpoint"?: [host, port]}]}"""
import json, socket, struct, sys

def attr(t, d): return struct.pack("=HH", 4 + len(d), t) + d + b"\0" * (-len(d) % 4)
def nest(t, d): return attr(t | 0x8000, d)
def call(typ, cmd, version, body):
    b = struct.pack("=BBH", cmd, version, 0) + body
    s.send(struct.pack("=IHHII", 16 + len(b), typ, 5, 1, 0) + b)  # request + ack
    data = b""
    while True:
        buf, off = s.recv(65536), 0
        while off + 16 <= len(buf):
            n, t = struct.unpack_from("=IH", buf, off)
            if t == 2:                                            # ack or error
                err = struct.unpack_from("=i", buf, off + 16)[0]
                if err: raise OSError(-err, "netlink call failed")
                return data
            data, off = buf[off + 20:off + n], off + ((n + 3) & ~3)

s = socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, 16)         # generic netlink
s.bind((0, 0)); s.settimeout(5)
reply, family = call(16, 3, 1, attr(2, b"wireguard\0")), None
while len(reply) >= 4:
    n, t = struct.unpack_from("=HH", reply)
    if t == 1: family = struct.unpack_from("=H", reply, 4)[0]
    reply = reply[(n + 3) & ~3:]

c, peers = json.load(sys.stdin), b""
for i, p in enumerate(c["peers"]):
    a = attr(1, bytes.fromhex(p["pub"])) + attr(3, struct.pack("=I", 2))
    if "endpoint" in p:
        host, port = p["endpoint"]
        a += attr(4, struct.pack("=H", socket.AF_INET) + struct.pack("!H", port) + socket.inet_aton(host) + b"\0" * 8)
        a += attr(5, struct.pack("=H", 1))                        # keepalive: dial out now
    ips = b"".join(nest(j, attr(1, struct.pack("=H", socket.AF_INET)) + attr(2, socket.inet_aton(ip)) + attr(3, b"\x20"))
                   for j, ip in enumerate(p["ips"]))
    peers += nest(i, a + nest(9, ips))
call(family, 1, 1, attr(2, c["dev"].encode() + b"\0") + attr(3, bytes.fromhex(c["key"]))
     + attr(5, struct.pack("=I", 1)) + attr(6, struct.pack("=H", c["port"])) + nest(8, peers))
