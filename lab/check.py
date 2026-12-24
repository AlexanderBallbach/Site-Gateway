"""Outside test machine: one ordinary TCP connection to the lab pump and one
tank-level read. Fixed address, read-only: it contains no write calls."""
import json, socket
from pymodbus.client import ModbusTcpClient
HOST = "10.66.20.20"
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
