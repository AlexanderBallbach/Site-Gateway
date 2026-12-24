"""Simulated tank and pump, Modbus TCP on port 502. No real equipment.
coil 0: pump on | holding 0: high-level setpoint (0.1 %)
discrete 0: high-level alarm | input 0: tank level (0.1 %)
input 1: number of Modbus writes accepted since start"""
import asyncio
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

writes = 0

class Counted(ModbusSequentialDataBlock):
    def setValues(self, address, values):
        global writes
        writes += 1
        super().setValues(address, values)

# Block address 1 is Modbus address 0; the simulation edits .values directly.
coil, hold = Counted(1, [False]), Counted(1, [800])
disc, inp = ModbusSequentialDataBlock(1, [False]), ModbusSequentialDataBlock(1, [600, 0])

async def tank():
    level = 600.0
    while True:
        await asyncio.sleep(0.2)
        level = min(1000.0, max(0.0, level + (2.0 if coil.values[0] else -0.4)))
        alarm = level >= hold.values[0]
        if alarm:
            coil.values[0] = False      # local interlock stops the pump
        disc.values[0] = alarm
        inp.values[:] = [int(level), writes & 0xFFFF]

async def main():
    task = asyncio.create_task(tank())
    ctx = ModbusServerContext(ModbusSlaveContext(di=disc, co=coil, hr=hold, ir=inp), single=True)
    await StartAsyncTcpServer(ctx, address=("0.0.0.0", 502))
    await task

asyncio.run(main())
