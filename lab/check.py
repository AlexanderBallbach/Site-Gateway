"""One ordinary TCP connection to a fixed lab address (the pump unless "screen"
or "gateway" is named) and one tank-level read. It contains no write calls."""
import json, socket, sys
from pymodbus.client import ModbusTcpClient
HOST = {"pump": "10.66.20.20", "screen": "10.66.20.30", "gateway": "10.66.30.1"}[(sys.argv[1:] or ["pump"])[0]]
out = {"connected": False, "level": None, "error": None}
try:
    socket.create_connection((HOST, 502), timeout=3).close()
    out["connected"] = True
    c = ModbusTcpClient(HOST, port=502, timeout=2)
    c.connect()
    out["level"] = c.read_input_registers(0, count=1).registers[0] / 10
    c.close()
except Exception as e:
    out["error"] = f"{type(e).__name__}: {e}"
print(json.dumps(out))
