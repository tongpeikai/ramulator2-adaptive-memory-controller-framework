#include <algorithm>
#include <cmath>
#include <limits>
#include <unordered_map>
#include "ramulator/base/param.h"
#include "ramulator/controller/controller_base.h"
#include "ramulator/controller/scheduler/i_scheduler.h"
namespace Ramulator {
class AdaptiveScheduler : public IScheduler, public Implementation {
  RAMULATOR_REGISTER_IMPLEMENTATION(IScheduler, AdaptiveScheduler, "Adaptive")
  ControllerBase* m_ctrl = nullptr; float m_pressure = 0, m_locality = 0, m_alpha = .125f;
  float m_age_weight = 1, m_hit_weight = 8, m_bank_weight = 2; Clk_t m_last_update = -1;
  std::unordered_map<int, uint32_t> m_bank_occupancy, m_bank_services, m_bank_conflicts;
  int m_last_bank = -1, m_last_row = -1;
  Clk_t m_starvation_threshold = 512;
  float m_fairness_weight = 0.25f;
  void init() override {
    m_ctrl = cast_parent<ControllerBase>();
    RAMULATOR_PARSE_PARAM(m_alpha, float, "ewma_alpha").default_val(.125f);
    RAMULATOR_PARSE_PARAM(m_age_weight, float, "age_weight").default_val(1.0f);
    RAMULATOR_PARSE_PARAM(m_hit_weight, float, "locality_weight").default_val(8.0f);
    RAMULATOR_PARSE_PARAM(m_bank_weight, float, "bank_balance_weight").default_val(2.0f);
    RAMULATOR_PARSE_PARAM(m_starvation_threshold, uint64_t, "starvation_threshold").default_val(512);
    RAMULATOR_PARSE_PARAM(m_fairness_weight, float, "fairness_weight").default_val(0.25f);
    m_alpha = std::clamp(m_alpha, .001f, 1.0f);
  }
  ReqBuffer::iterator get_best_request(ReqBuffer& buffer, RequestFilterRef filter) override {
    if (buffer.size() == 0) return buffer.end();
    const float pressure = float(buffer.size()) / float(std::max<size_t>(1, buffer.max_size));
    m_pressure += m_alpha * (pressure - m_pressure);
    m_bank_occupancy.clear(); m_bank_conflicts.clear();
    for (auto& pending : buffer) {
      const int b = m_ctrl->m_device.get_flat_bank_id(pending.addr_vec);
      if (b >= 0) {
        ++m_bank_occupancy[b];
        if (m_ctrl->m_device.check_node_open(pending.final_command, pending.addr_vec, m_ctrl->m_clk) &&
            !m_ctrl->m_device.check_rowbuffer_hit(pending.final_command, pending.addr_vec, m_ctrl->m_clk)) ++m_bank_conflicts[b];
      }
    }
    if (m_last_update != m_ctrl->m_clk) { m_last_update=m_ctrl->m_clk; }
    auto best=buffer.end(); double best_score=-std::numeric_limits<double>::infinity();
    for (auto it=buffer.begin(); it!=buffer.end(); ++it) {
      it->command=m_ctrl->get_preq_command(it->final_command,it->addr_vec);
      if (filter && !filter(*it)) continue;
      if (!m_ctrl->check_timing(it->command,it->addr_vec)) continue;
      const bool hit=m_ctrl->m_device.check_rowbuffer_hit(it->final_command,it->addr_vec,m_ctrl->m_clk);
      const int bank=m_ctrl->m_device.get_flat_bank_id(it->addr_vec);
      const int row = it->addr_vec.empty() ? -1 : it->addr_vec.back();
      const bool observed_local = bank == m_last_bank && row == m_last_row;
      const float locality = std::clamp(m_locality + (observed_local ? m_alpha : 0.0f), 0.0f, 1.0f);
      const double age=std::max<Clk_t>(0,m_ctrl->m_clk-it->arrive);
      const double starvation = age >= m_starvation_threshold ? 1.0e9 + age : 0.0;
      const double fairness = 0.0; // QoS service accounting is owned by ControllerBase at retirement.
      const double pressure_weight = 1.0 + 2.0 * m_pressure;
      const double bank_load = bank >= 0 ? double(m_bank_occupancy[bank] + m_bank_conflicts[bank]) / double(1 + m_bank_services[bank]) : 0.0;
      const double score=starvation+m_age_weight*std::min(age,1000000.0)+m_hit_weight*pressure_weight*(hit?1+locality:0)+m_bank_weight/(1.0+bank_load)-fairness;
      if (score>best_score || (score==best_score && (best==buffer.end() || it->arrive<best->arrive))) { best=it; best_score=score; }
    }
    if (best == buffer.end()) m_ctrl->record_timing_wait();
    else {
      const int bank=m_ctrl->m_device.get_flat_bank_id(best->addr_vec);
      if (best->addr_vec.size()) { m_last_bank=bank; m_last_row=best->addr_vec.back();
        const bool hit = m_ctrl->m_device.check_rowbuffer_hit(best->final_command, best->addr_vec, m_ctrl->m_clk);
        m_locality += m_alpha * ((hit?1.0f:0.0f)-m_locality);
      }
    }
    return best;
  }
};
}
