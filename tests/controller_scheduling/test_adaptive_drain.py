import ramulator
import tests.controller_scheduling.harness as cs


def test_adaptive_drain_switches_between_write_and_read_service():
    dram = ramulator.dram.DDR5(org_preset="DDR5_16Gb_x8", timing_preset="DDR5_6400AN")
    dut = cs.ControllerUnderTest.make_generic_ddr(
        dram,
        scheduler=ramulator.scheduler.Adaptive(),
        row_policy=ramulator.row_policy.Open(),
        adaptive_drain=True,
        wr_low_watermark=0.1,
        wr_high_watermark=0.3,
        max_write_drain_cycles=8,
    )
    for i in range(12):
        dut.send_request("Write", dut.addr_vec(Rank=0, BankGroup=0, Bank=i % 4, Row=i, Column=0))
    for i in range(4):
        dut.send_request("Read", dut.addr_vec(Rank=0, BankGroup=0, Bank=i % 4, Row=i + 16, Column=0))
    dut.run_until_idle(max_ticks=4096)
    stats = dut.stats()
    assert stats["num_write_reqs_served"] == 12
    assert stats["num_read_reqs_served"] == 4
    assert stats["read_write_turnarounds"] >= 1


def test_drain_off_does_not_apply_adaptive_timeout():
    dram = ramulator.dram.DDR5(org_preset="DDR5_16Gb_x8", timing_preset="DDR5_6400AN")
    dut = cs.ControllerUnderTest.make_generic_ddr(dram, adaptive_drain=False, max_write_drain_cycles=1)
    for i in range(4):
        dut.send_request("Write", dut.addr_vec(Rank=0, BankGroup=0, Bank=i, Row=0, Column=0))
    dut.run_until_idle(max_ticks=1024)
    assert dut.stats()["num_write_reqs_served"] == 4
