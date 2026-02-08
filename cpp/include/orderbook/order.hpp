#pragma once

#include <cstdint>
#include <string>
#include <chrono>

namespace quantarena {

enum class Side : uint8_t {
    Buy = 0,
    Sell = 1
};

enum class OrderType : uint8_t {
    Limit = 0,
    Market = 1,
    Cancel = 2
};

enum class OrderStatus : uint8_t {
    New = 0,
    PartiallyFilled = 1,
    Filled = 2,
    Cancelled = 3,
    Rejected = 4
};

struct Order {
    uint64_t order_id;
    uint64_t agent_id;
    Side side;
    OrderType type;
    OrderStatus status;
    double price;
    int64_t quantity;
    int64_t filled_quantity;
    uint64_t timestamp_ns;
    
    Order() : order_id(0), agent_id(0), side(Side::Buy), type(OrderType::Limit),
              status(OrderStatus::New), price(0.0), quantity(0), filled_quantity(0),
              timestamp_ns(0) {}
    
    Order(uint64_t id, uint64_t agent, Side s, OrderType t, double p, int64_t qty)
        : order_id(id), agent_id(agent), side(s), type(t), status(OrderStatus::New),
          price(p), quantity(qty), filled_quantity(0) {
        timestamp_ns = static_cast<uint64_t>(
            std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::high_resolution_clock::now().time_since_epoch()
            ).count()
        );
    }
    
    int64_t remaining_quantity() const {
        return quantity - filled_quantity;
    }
    
    bool is_filled() const {
        return filled_quantity >= quantity;
    }
    
    bool is_active() const {
        return status == OrderStatus::New || status == OrderStatus::PartiallyFilled;
    }
};

struct Fill {
    uint64_t fill_id;
    uint64_t buy_order_id;
    uint64_t sell_order_id;
    uint64_t buy_agent_id;
    uint64_t sell_agent_id;
    double price;
    int64_t quantity;
    uint64_t timestamp_ns;
    
    Fill() : fill_id(0), buy_order_id(0), sell_order_id(0), buy_agent_id(0),
             sell_agent_id(0), price(0.0), quantity(0), timestamp_ns(0) {}
    
    Fill(uint64_t id, uint64_t buy_id, uint64_t sell_id, uint64_t buy_agent,
         uint64_t sell_agent, double p, int64_t qty)
        : fill_id(id), buy_order_id(buy_id), sell_order_id(sell_id),
          buy_agent_id(buy_agent), sell_agent_id(sell_agent), price(p), quantity(qty) {
        timestamp_ns = static_cast<uint64_t>(
            std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::high_resolution_clock::now().time_since_epoch()
            ).count()
        );
    }
};

}
