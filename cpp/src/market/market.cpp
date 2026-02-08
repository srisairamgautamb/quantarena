#include "market/market.hpp"
#include <chrono>

namespace quantarena {

Market::Market(const MarketConfig& config)
    : engine_(config.tick_size), config_(config), next_order_id_(1), step_count_(0) {
    engine_.set_fill_callback([this](const Fill& fill) {
        on_fill(fill);
    });
}

bool Market::submit_order(uint64_t agent_id, Side side, OrderType type,
                          double price, int64_t quantity) {
    if (agents_.find(agent_id) == agents_.end()) {
        return false;
    }
    
    if (quantity > config_.max_order_size || quantity <= 0) {
        return false;
    }
    
    Order order(next_order_id_++, agent_id, side, type, price, quantity);
    
    auto result = engine_.submit_order(order);
    
    agents_[agent_id].orders_submitted++;
    
    OrderSubmitEvent event_data{
        order.order_id,
        agent_id,
        static_cast<int8_t>(side),
        price,
        quantity
    };
    
    Event event(
        EventType::OrderSubmit,
        static_cast<uint64_t>(
            std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::high_resolution_clock::now().time_since_epoch()
            ).count()
        ),
        event_data
    );
    
    emit_event(event);
    
    return true;
}

bool Market::cancel_order(uint64_t order_id) {
    return engine_.cancel_order(order_id);
}

void Market::register_agent(uint64_t agent_id, double initial_cash) {
    AgentState state;
    state.agent_id = agent_id;
    state.position = 0;
    state.cash = initial_cash;
    state.pnl = 0.0;
    state.orders_submitted = 0;
    state.orders_filled = 0;
    state.orders_cancelled = 0;
    
    agents_[agent_id] = state;
}

AgentState Market::get_agent_state(uint64_t agent_id) const {
    auto it = agents_.find(agent_id);
    if (it != agents_.end()) {
        return it->second;
    }
    return AgentState{};
}

void Market::on_fill(const Fill& fill) {
    auto buyer_it = agents_.find(fill.buy_agent_id);
    if (buyer_it != agents_.end()) {
        buyer_it->second.position += fill.quantity;
        buyer_it->second.cash -= fill.price * fill.quantity;
        buyer_it->second.orders_filled++;
    }
    
    auto seller_it = agents_.find(fill.sell_agent_id);
    if (seller_it != agents_.end()) {
        seller_it->second.position -= fill.quantity;
        seller_it->second.cash += fill.price * fill.quantity;
        seller_it->second.orders_filled++;
    }
    
    TradeEvent trade_data{
        fill.fill_id,
        fill.price,
        fill.quantity,
        fill.buy_agent_id,
        fill.sell_agent_id
    };
    
    Event event(EventType::Trade, fill.timestamp_ns, trade_data);
    emit_event(event);
}

void Market::emit_event(const Event& event) {
    if (event_callback_) {
        event_callback_(event);
    }
}

void Market::step() {
    step_count_++;
}

void Market::reset() {
    engine_.reset();
    next_order_id_ = 1;
    step_count_ = 0;
    
    for (auto& [id, state] : agents_) {
        state.position = 0;
        state.pnl = 0.0;
        state.orders_submitted = 0;
        state.orders_filled = 0;
        state.orders_cancelled = 0;
    }
}

}
