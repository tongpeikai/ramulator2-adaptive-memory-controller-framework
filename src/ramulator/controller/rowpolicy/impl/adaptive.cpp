#include <algorithm>
#include "ramulator/base/param.h"
#include "ramulator/controller/controller_base.h"
#include "ramulator/controller/rowpolicy/i_row_policy.h"
namespace Ramulator {
class AdaptiveRowPolicy : public IRowPolicy, public Implementation {
  RAMULATOR_REGISTER_IMPLEMENTATION(IRowPolicy, AdaptiveRowPolicy, "AdaptiveRow")
  ControllerBase* m_ctrl=nullptr; DRAMDevice* m_dev=nullptr; int m_prepb=-1; int m_idle=64; float m_hit_ewma=0;
  std::vector<Clk_t> m_last_access;
  void init() override {
    m_ctrl=cast_parent<ControllerBase>(); m_dev=&m_ctrl->m_device;
    RAMULATOR_PARSE_PARAM(m_idle,int,"idle_threshold").default_val(64);
    m_prepb=m_dev->m_spec->get_command_id("PREpb");
    m_last_access.assign(m_dev->m_bank_nodes.size(), -1);
  }
  void try_upgrade_command(Request& req) override {
    if (req.addr_vec.empty() || req.command<0) return;
    const bool hit=m_dev->check_rowbuffer_hit(req.final_command,req.addr_vec,m_ctrl->m_clk);
    m_hit_ewma += .125f*((hit?1.0f:0.0f)-m_hit_ewma);
    // Close only when locality is low; this is opportunistic and never bypasses timing.
    const char* close_name = req.type_id == Request::Type::Write ? "WRA" : "RDA";
    if (!hit && m_hit_ewma < .35f && req.command==req.final_command && m_dev->m_spec->has_command(close_name)) {
      const int close_cmd=m_dev->m_spec->get_command_id(close_name);
      if (m_ctrl->check_timing(close_cmd,req.addr_vec)) { req.command=close_cmd; req.final_command=close_cmd; }
    }
  }
  void on_issue(const Request& req) override {
    if (req.addr_vec.empty()) return;
    const int bank = m_dev->get_flat_bank_id(req.addr_vec);
    if (bank >= 0 && bank < static_cast<int>(m_last_access.size()) &&
        m_dev->m_spec->command_meta[req.command].is_accessing) m_last_access[bank] = m_ctrl->m_clk;
  }
  void pre_schedule() override {
    for (int bank = 0; bank < static_cast<int>(m_last_access.size()); ++bank) {
      if (m_last_access[bank] < 0 || m_ctrl->m_clk - m_last_access[bank] < m_idle) continue;
      AddrVec_t addr(m_dev->m_spec->level_count, -1);
      for (auto* node = m_dev->m_bank_nodes[bank]; node; node = node->m_parent_node) addr[node->m_level] = node->m_node_id;
      if (!m_dev->check_node_open(m_prepb, addr, m_ctrl->m_clk) || !m_ctrl->check_timing(m_prepb, addr)) continue;
      Request close(std::move(addr), Request::Cmd, m_prepb);
      if (m_ctrl->priority_send(close)) m_last_access[bank] = m_ctrl->m_clk;
    }
  }
};
}
