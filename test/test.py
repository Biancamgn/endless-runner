# SPDX-FileCopyrightText: (c) 2026 Bianca Manganaan
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge

# 640x480 @ 60Hz
H_TOTAL = 800
V_TOTAL = 525

HSYNC_BIT = 7
VSYNC_BIT = 3


def hsync(dut):
    return (int(dut.uo_out.value) >> HSYNC_BIT) & 1


def vsync(dut):
    return (int(dut.uo_out.value) >> VSYNC_BIT) & 1


def rgb(dut):
    v = int(dut.uo_out.value)
    r = ((v >> 0) & 1) << 1 | ((v >> 4) & 1)
    g = ((v >> 1) & 1) << 1 | ((v >> 5) & 1)
    b = ((v >> 2) & 1) << 1 | ((v >> 6) & 1)
    return r, g, b


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 40, units="ns").start())  # ~25 MHz
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)


async def next_hsync_fall(dut):
    """Advance to the clock edge where hsync goes low. Returns cycles waited."""
    n = 0
    prev = hsync(dut)
    while True:
        await RisingEdge(dut.clk)
        n += 1
        cur = hsync(dut)
        if prev == 1 and cur == 0:
            return n
        prev = cur


@cocotb.test()
async def test_reset(dut):
    """The design comes out of reset and drives its outputs."""
    await start(dut)
    assert dut.uo_out.value.is_resolvable, "outputs are X after reset"
    assert int(dut.uio_oe.value) == 0, "bidirectional pins should stay inputs"


@cocotb.test()
async def test_hsync_period(dut):
    """One scanline is exactly 800 pixel clocks."""
    await start(dut)
    await next_hsync_fall(dut)
    for i in range(5):
        n = await next_hsync_fall(dut)
        assert n == H_TOTAL, f"scanline {i}: {n} clocks, expected {H_TOTAL}"


@cocotb.test()
async def test_vsync_period(dut):
    """One frame is exactly 525 scanlines."""
    await start(dut)

    # line up on a vsync falling edge
    prev = vsync(dut)
    while True:
        await RisingEdge(dut.clk)
        cur = vsync(dut)
        if prev == 1 and cur == 0:
            break
        prev = cur

    n = 0
    prev = vsync(dut)
    while True:
        await RisingEdge(dut.clk)
        n += 1
        cur = vsync(dut)
        if prev == 1 and cur == 0:
            break
        prev = cur

    assert n == H_TOTAL * V_TOTAL, \
        f"frame is {n} clocks, expected {H_TOTAL * V_TOTAL}"


@cocotb.test()
async def test_blanking_is_black(dut):
    """Colour must be zero outside the visible area, or the monitor loses sync."""
    await start(dut)
    await next_hsync_fall(dut)          # now inside horizontal blanking
    for _ in range(40):
        await RisingEdge(dut.clk)
        assert rgb(dut) == (0, 0, 0), f"non-black pixel during blanking: {rgb(dut)}"


@cocotb.test()
async def test_scene_is_drawn(dut):
    """A visible scanline contains road grey, grass green and kerb white."""
    await start(dut)

    # skip to a scanline in the middle of the picture
    await next_hsync_fall(dut)
    for _ in range(300):
        await next_hsync_fall(dut)

    # walk one full line and collect what appears
    seen = set()
    for _ in range(H_TOTAL):
        await RisingEdge(dut.clk)
        seen.add(rgb(dut))

    assert (1, 1, 1) in seen, "no road pixels on this line"
    assert any(c[1] > c[0] and c[1] > c[2] for c in seen), "no grass on this line"
    assert (3, 3, 3) in seen, "no kerb or centre line on this line"

    dut._log.info(f"{len(seen)} distinct colours on the scanline")
