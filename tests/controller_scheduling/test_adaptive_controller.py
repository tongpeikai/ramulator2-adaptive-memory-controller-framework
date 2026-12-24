import ramulator
import tests.controller_scheduling.harness as cs


def test_adaptive_scheduler_and_row_policy_complete_requests():
    dram = ramulator.dram.DDR5(org_preset="DDR5_16Gb_x8", timing_preset="DDR5_6400AN")
    dut = cs.ControllerUnderTest.make_generic_ddr(
        dram,
        scheduler=ramulator.scheduler.Adaptive(ewma_alpha=0.25, age_weight=1.0, starvation_threshold=1,
                                               fairness_weight=0.25),
        row_policy=ramulator.row_policy.AdaptiveRow(idle_threshold=8),
    )
    dut.send_request("Read", dut.addr_vec(Rank=0, BankGroup=0, Bank=0, Row=0, Column=0))
    dut.send_request("Read", dut.addr_vec(Rank=0, BankGroup=0, Bank=0, Row=0, Column=8))
    history = dut.run_until_idle(max_ticks=512)
    dut.assert_commands(["ACT", "RD", "RD"], history=history)
    stats = dut.stats()
    assert stats["max_waiting_time"] >= 0
    assert stats["read_write_turnarounds"] >= 0
    assert stats["bank_conflicts"] >= 0
    assert stats["timing_wait_cycles"] >= 0
    assert 0 <= stats["p50_read_latency"] <= stats["p95_read_latency"] <= stats["p99_read_latency"]
