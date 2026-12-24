# Site gateway lab (defensive only)

Shows that a simulated pump is reachable from an outside network with plain
routing, and is not reachable once a default-drop gateway sits in between,
while the local screen keeps working. No real equipment, no attack tools.

    python3 -m venv venv && venv/bin/pip install -r requirements.txt   # once
    sudo ./run.sh   # about 30 s, prints PASS/FAIL, cleans up after itself
    sudo ./teardown.sh   # only needed if a run was interrupted; keeps all files

    outside 10.66.10.10 -- gw 10.66.10.1 | 10.66.20.1 -- pump 10.66.20.20:502
                                                      -- screen 10.66.20.30

- `pump.py` tank simulator (Modbus TCP), `screen.py` local screen,
  `check.py` outside check (one connection, one level read, no writes),
  `gateway.nft` rules, `droplog.py` prints dropped packets, `lab.py` the test.
- "Before" is the same gw machine routing with no rules; "After" loads the rules.
- Everything runs in one throwaway namespace sandbox with no link to the
  machine's own network. Needs Linux, root, Python 3, nftables and iproute2.

Limits: all traffic from outside is dropped, so there is no permitted remote
access yet. Namespaces share this machine's kernel, and the gateway is a plain
nftables box, not a hardened product. The check is a normal connection, not a
security test.
