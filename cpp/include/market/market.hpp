#pragma once

#include "../orderbook/matching_engine.hpp"
#include "event.hpp"
#include <vector>
#include <queue>
#include <functional>

namespace quantarena {

struct MarketConfig {
    double initial_price = 100.0;
    double tick_size = 0.01;
    int max_order_size = 1000;
    int max_position = 10000;
};

struct AgentState {
    uint64_t agent_id;
    int64_t position;
    double cash;
    double pnl;
    int64_t orders_submitted;
    int64_t orders_filled;
    int64_t orders_cancelled;
};

class Market {
public:
    using EventCallback = std::function<void(const Event&)>;
    
    explicit Market(const MarketConfig& config = MarketConfig());
    
    bool submit_order(uint64_t agent_id, Side side, OrderType type,
                      double price, int64_t quantity);
    bool cancel_order(uint64_t order_id);
    
    void register_agent(uint64_t agent_id, double initial_cash);
    AgentState get_agent_state(uint64_t agent_id) const;
    
    void set_event_callback(EventCallback callback) { event_callback_ = callback; }
    
    const MatchingEngine& get_engine() const { return engine_; }
    double current_price() const { return engine_.last_trade_price(); }
    uint64_t current_step() const { return step_count_; }
    
    void step();
    void reset();

private:
    MatchingEngine engine_;
    MarketConfig config_;
    EventCallback event_callback_;
    
    std::unordered_map<uint64_t, AgentState> agents_;
    uint64_t next_order_id_;
    uint64_t step_count_;
    
    void on_fill(const Fill& fill);
    void emit_event(const Event& event);
};

}
