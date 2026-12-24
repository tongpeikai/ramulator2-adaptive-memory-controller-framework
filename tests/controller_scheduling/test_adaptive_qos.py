import ramulator
import tests.controller_scheduling.harness as cs


def test_adaptive_qos_serves_multiple_sources_and_completes_all_requests():
    dram = ramulator.dram.DDR5(org_preset="DDR5_16Gb_x8", timing_preset="DDR5_6400AN")
    dut = cs.ControllerUnderTest.make_generic_ddr(
        dram,
        scheduler=ramulator.scheduler.Adaptive(starvation_threshold=4, fairness_weight=1.0),
        row_policy=ramulator.row_policy.Open(),
        num_cores=2,
    )
    for i in range(24):
        dut.send_request("Read", dut.addr_vec(Rank=0, BankGroup=0, Bank=i % 4, Row=i // 4, Column=0),
                         source_id=i % 2)
    dut.run_until_idle(max_ticks=4096)
    stats = dut.stats()
    assert stats["num_read_reqs"] == 24
    assert stats["num_read_reqs_served"] == 24
    assert stats["served_core_0"] > 0
    assert stats["served_core_1"] > 0


def test_forwarded_read_is_counted_once_at_completion():
    dram = ramulator.dram.DDR5(org_preset="DDR5_16Gb_x8", timing_preset="DDR5_6400AN")
    dut = cs.ControllerUnderTest.make_generic_ddr(dram, num_cores=2)
    addr = dut.addr_vec(Rank=0, BankGroup=0, Bank=0, Row=1, Column=0)
    dut.send_request("Write", addr, source_id=0)
    dut.send_request("Read", addr, source_id=1)
    dut.run_until_idle(max_ticks=1024)
    stats = dut.stats()
    assert stats["num_read_reqs_forwarded"] == 1
    assert stats["num_read_reqs_served"] == 1
    assert stats["avg_read_latency"] > 0
