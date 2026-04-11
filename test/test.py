# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ClockCycles

CLK_PERIOD_NS = 15.62  # ~64MHz

# =========================
# UTIL
# =========================
async def reset_dut(dut):
    dut._log.info("Reset DUT")
    dut.rst_n.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.ena.value = 1
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 10)

def get_outputs(dut):
    if not dut.uo_out.value.is_resolvable:
        return {"WDTEN": 0, "OE": 0, "AE": 0, "OR": 0}
    val = int(dut.uo_out.value)
    return {
        "WDTEN": (val >> 0) & 1,
        "OE":    (val >> 1) & 1,
        "AE":    (val >> 2) & 1,
        "OR":    (val >> 3) & 1,
    }

async def monitor(dut):
    last_uo = None
    while True:
        await RisingEdge(dut.clk)
        current_uo = dut.uo_out.value.binstr
        # GIẢM LOG: Chỉ in khi đầu ra uo_out thay đổi
        if current_uo != last_uo:
            dut._log.info(f"[MON] ui={dut.ui_in.value.binstr} uo={current_uo}")
            last_uo = current_uo

async def measure_timeout_cycles(dut, ui_val, max_cycles=200000):
    dut.ui_in.value = ui_val
    dut.uio_in.value = 0
    for i in range(max_cycles):
        await RisingEdge(dut.clk)
        out = get_outputs(dut)
        if out["OE"] == 1:
            return i
    return None

# =========================
# MAIN TEST
# =========================
@cocotb.test()
async def test_wdt_full(dut):
    dut._log.info("==== START WDT TEST ====")
    clock = Clock(dut.clk, CLK_PERIOD_NS, unit="ns")
    cocotb.start_soon(clock.start())
    cocotb.start_soon(monitor(dut))

    await reset_dut(dut)

    # TEST 1 & 2: Basic Enable
    dut.ui_in.value = 0b00000001
    await ClockCycles(dut.clk, 10)
    assert get_outputs(dut)["WDTEN"] == 1

    # TEST 4: Wrong password (AE check)
    dut.ui_in.value = 0b00000011 
    dut.uio_in.value = 0b11111111
    await ClockCycles(dut.clk, 5)
    assert get_outputs(dut)["AE"] == 1

    dut._log.info("==== ALL TEST PASSED ====")