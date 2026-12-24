"""Runs inside the sandbox made by run.sh. Prints PASS/FAIL from real results."""
import json, os, socket, subprocess, sys, time
LAB = "/run/lab"; PY = f"{LAB}/venv/bin/python"; fails = 0
def sh(c): subprocess.run(c, shell=True, check=True)
def ns(n, user=True):
    drop = ["setpriv", "--reuid=65534", "--regid=65534", "--clear-groups", "--no-new-privs"] if user else []
    return ["nsenter", f"--net=/run/netns/{n}"] + drop
def run(n, *a):
    r = subprocess.run(ns(n) + [PY, *a], capture_output=True, text=True, timeout=30)
    print(f"  [{n}] {' '.join(os.path.basename(x) for x in a)} -> {(r.stdout + r.stderr).strip()}")
    return json.loads(r.stdout) if r.returncode == 0 else {}
def screen(*a): return run("screen", f"{LAB}/screen.py", *a)
def check(): return run("outside", f"{LAB}/check.py")
def test(name, ok):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name, flush=True)
def bg(n, script, user=True):
    log = open(f"{LAB}/logs/{script[:-3]}.log", "w")
    return subprocess.Popen(ns(n, user) + [PY, "-u", f"{LAB}/{script}"], stdout=log, stderr=log)
def drops():
    j = json.loads(subprocess.check_output(ns("gw", False) + ["nft", "-j", "list", "counters"]))
    return {c["counter"]["name"]: c["counter"]["packets"] for c in j["nftables"] if "counter" in c}

print("== Build networks")
assert [i[1] for i in socket.if_nameindex()] == ["lo"], "not in an empty namespace, refusing"
for b in ("br-out", "br-plant"): sh(f"ip link add {b} type bridge && ip link set {b} up")
for n in ("outside", "gw", "pump", "screen"):
    sh(f"ip netns add {n}")
    sh(f"nsenter --net=/run/netns/{n} sh -c 'ip link set lo up; [ ! -d /proc/sys/net/ipv6 ] || {{ echo 1 > /proc/sys/net/ipv6/conf/all/disable_ipv6 && echo 1 > /proc/sys/net/ipv6/conf/default/disable_ipv6; }}'")
def link(n, dev, br, ip, port):
    sh(f"ip link add {port} type veth peer name {dev} netns {n} && ip link set {port} master {br} up")
    sh(f"nsenter --net=/run/netns/{n} sh -c 'ip addr add {ip}/24 dev {dev}; ip link set {dev} up'")
link("outside", "eth0", "br-out", "10.66.10.10", "p-out")
link("gw", "outside0", "br-out", "10.66.10.1", "p-gwo")
link("gw", "plant0", "br-plant", "10.66.20.1", "p-gwp")
link("pump", "eth0", "br-plant", "10.66.20.20", "p-pump")
link("screen", "eth0", "br-plant", "10.66.20.30", "p-scr")
sh("nsenter --net=/run/netns/outside ip route add 10.66.20.0/24 via 10.66.10.1")
sh("nsenter --net=/run/netns/pump ip route add 10.66.10.0/24 via 10.66.20.1")
sh("nsenter --net=/run/netns/pump sh -c 'echo 0 > /proc/sys/net/ipv4/ip_unprivileged_port_start'")
sh("nsenter --net=/run/netns/gw sh -c 'echo 1 > /proc/sys/net/ipv4/ip_forward'")
pump = bg("pump", "pump.py"); time.sleep(2)

print("== Isolation")
code = """import socket
r=[]
for t in [("1.1.1.1",443),("8.8.8.8",53),("192.0.2.1",80),("198.51.100.1",22)]:
    try: socket.create_connection(t,2).close(); r.append("OPEN")
    except OSError as e: r.append(e.strerror or "timeout")
import json; print(json.dumps(r))"""
for n in ("outside", "pump", "screen", "gw"):
    r = subprocess.run(ns(n) + [PY, "-c", code], capture_output=True, text=True, timeout=30)
    routes = subprocess.check_output(ns(n) + ["ip", "route"], text=True).split("\n")
    print(f"  [{n}] internet x2, other networks x2 -> {r.stdout.strip()}")
    test(f"{n}: no route out of the lab", r.stdout.count("Network is unreachable") == 4
         and not any(x.startswith("default") for x in routes))

print("== Before: plain routing, no filter")
a = screen(); time.sleep(3); b = screen()
test("tank level changes over time", bool(a and b) and a["level"] != b["level"])
o = check()
test("outside connects to the pump and reads the level", o.get("connected") is True and o.get("level") is not None)

print("== After: gateway rules loaded")
sh(f"nsenter --net=/run/netns/gw nft -f {LAB}/gateway.nft")
log = bg("gw", "droplog.py", user=False); time.sleep(1)
w0, d0 = screen(), drops()
o = check()
w1, d1 = screen(), drops()
print(f"  gateway drop counters: {d0} -> {d1}")
test("outside can no longer connect", o.get("connected") is False and o.get("level") is None)
test("forward drop counter rose", d1["outside_fwd"] > d0["outside_fwd"])
test("no writes reached the pump, setpoint and pump state unchanged", bool(w0 and w1)
     and all(w0[k] == w1[k] for k in ("writes", "setpoint", "pump")))
time.sleep(0.5)
lines = [l for l in open(f"{LAB}/logs/droplog.log").read().splitlines() if "OUTSIDE-FWD" in l]
print("  " + (lines[0] if lines else "no log lines"))
test("the dropped connection was logged", any("dst 10.66.20.20" in l and l.endswith("dport 502") for l in lines))

def control(label):
    s = screen("setpoint", "75"); p = screen("pump", "on"); time.sleep(3); q = screen(); r = screen("pump", "off"); z = screen("setpoint", "80")
    test(f"local screen reads and controls the pump ({label})", all((s, p, q, r, z)) and s["setpoint"] == 75
         and p["pump"] and q["level"] > p["level"] and not r["pump"] and z["setpoint"] == 80)
control("gateway up")

print("== Gateway down")
log.kill(); log.wait()
sh("ip link del p-gwo; ip link del p-gwp; ip netns del gw")
test("gateway namespace is gone", not os.path.exists("/run/netns/gw"))
control("gateway down")
test("outside still cannot connect", check().get("connected") is False)
pump.kill(); pump.wait()
print(f"\nRESULT: {'PASS' if not fails else f'FAIL ({fails} failed)'}")
sys.exit(bool(fails))
