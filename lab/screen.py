"""Local screen on the plant network: read | pump on|off | setpoint PERCENT"""
import json, sys
from pymodbus.client import ModbusTcpClient

def ok(r):
    if r.isError():
        sys.exit(f"modbus error: {r}")
    return r

c = ModbusTcpClient("10.66.20.20", port=502, timeout=2)
if not c.connect():
    sys.exit("screen: pump not reachable")
a = sys.argv[1:] or ["read"]
if a[0] == "pump" and a[1:] in (["on"], ["off"]):
    ok(c.write_coil(0, a[1] == "on"))
elif a[0] == "setpoint" and len(a) == 2 and 0 <= float(a[1]) <= 100:
    ok(c.write_register(0, round(float(a[1]) * 10)))
elif a != ["read"]:
    sys.exit(__doc__)
i = ok(c.read_input_registers(0, count=2)).registers
print(json.dumps({"level": i[0] / 10, "pump": bool(ok(c.read_coils(0, count=1)).bits[0]),
    "setpoint": ok(c.read_holding_registers(0, count=1)).registers[0] / 10,
    "alarm": bool(ok(c.read_discrete_inputs(0, count=1)).bits[0]), "writes": i[1]}))
c.close()
