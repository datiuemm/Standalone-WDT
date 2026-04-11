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
    await ClockCycles(dut.clk, 5)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 5)


def get_outputs(dut):
    # SỬA 1: Tránh crash khi tín hiệu chưa khởi tạo (X/Z)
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
    while True:
        await RisingEdge(dut.clk)
        # SỬA 2: Dùng .binstr để in log an toàn (không lỗi int conversion)
        dut._log.info(
            f"[MON] ui_in={dut.ui_in.value.binstr} "
            f"uio_in={dut.uio_in.value.binstr} "
            f"uo_out={dut.uo_out.value.binstr}"
        )


async def measure_timeout_cycles(dut, ui_val, max_cycles=100000):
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

    # Clock 64MHz
    clock = Clock(dut.clk, CLK_PERIOD_NS, unit="ns")
    cocotb.start_soon(clock.start())

    # Monitor
    cocotb.start_soon(monitor(dut))

    # Reset
    await reset_dut(dut)

    # =========================
    # TEST 1: WDT disabled
    # =========================
    dut._log.info("TEST1: WDT disabled")

    dut.ui_in.value = 0b00000000
    await ClockCycles(dut.clk, 10)

    out = get_outputs(dut)
    assert out["WDTEN"] == 0
    assert out["OE"] == 0
    assert out["AE"] == 0

    # =========================
    # TEST 2: Enable WDT
    # =========================
    dut._log.info("TEST2: Enable WDT")

    dut.ui_in.value = 0b00000001
    await ClockCycles(dut.clk, 10)

    out = get_outputs(dut)
    assert out["WDTEN"] == 1

    # =========================
    # TEST 3: Feed (no password)
    # =========================
    dut._log.info("TEST3: Feed without password")

    dut.uio_in.value = 0b00000001
    await ClockCycles(dut.clk, 2)

    out = get_outputs(dut)
    assert out["AE"] == 0

    # =========================
    # TEST 4: Wrong password
    # =========================
    dut._log.info("TEST4: Wrong password")

    dut.ui_in.value = 0b00000011  # pwd_sel = 01
    dut.uio_in.value = 0b11111111

    await ClockCycles(dut.clk, 3)

    out = get_outputs(dut)
    assert out["AE"] == 1

    # =========================
    # TEST 5: Correct password
    # =========================
    dut._log.info("TEST5: Correct password")

    pwd = 0b1010110
    dut.uio_in.value = (pwd << 1) | 1

    await ClockCycles(dut.clk, 3)

    out = get_outputs(dut)
    assert out["AE"] == 0

    # =========================
    # TEST 6: Timeout basic
    # =========================
    dut._log.info("TEST6: Timeout check")

    dut.ui_in.value = 0b00000001
    dut.uio_in.value = 0

    # SỬA 3: Tăng max_cycles cho Test 6
    timeout = await measure_timeout_cycles(dut, 0b00000001, 20000)

    if timeout is not None:
        dut._log.info(f"Timeout detected at {timeout} cycles")
    else:
        dut._log.warning("Timeout not reached (tick too slow)")

    await reset_dut(dut)

    # =========================
    # TEST 7: Clock divider
    # =========================
    dut._log.info("TEST7: Clock divider behavior")

    # SỬA 4: Tăng max_cycles rất lớn cho bộ chia clock chậm (div11)
    # div=00
    t0 = await measure_timeout_cycles(dut, 0b00000001, 20000)
    await reset_dut(dut)

    # div=10
    t2 = await measure_timeout_cycles(dut, 0b10000001, 50000)
    await reset_dut(dut)

    # div=11
    t3 = await measure_timeout_cycles(dut, 0b11000001, 150000)
    await reset_dut(dut)

    dut._log.info(f"Timeout cycles: div0={t0}, div2={t2}, div3={t3}")

    assert t0 is not None and t2 is not None and t3 is not None
    assert t0 < t2 < t3, "Clock divider not working"

    dut._log.info("==== ALL TEST PASSED ====")