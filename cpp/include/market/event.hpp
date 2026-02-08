#pragma once

#include <cstdint>
#include <string>
#include <variant>

namespace quantarena {

enum class EventType : uint8_t {
    OrderSubmit = 0,
    OrderCancel = 1,
    OrderFill = 2,
    Trade = 3,
    BookUpdate = 4,
    MarketOpen = 5,
    MarketClose = 6
};

struct OrderSubmitEvent {
    uint64_t order_id;
    uint64_t agent_id;
    int8_t side;
    double price;
    int64_t quantity;
};

struct OrderCancelEvent {
    uint64_t order_id;
    uint64_t agent_id;
};

struct TradeEvent {
    uint64_t trade_id;
    double price;
    int64_t quantity;
    uint64_t buyer_id;
    uint64_t seller_id;
};

struct BookUpdateEvent {
    double best_bid;
    double best_ask;
    int64_t bid_volume;
    int64_t ask_volume;
};

using EventData = std::variant<
    OrderSubmitEvent,
    OrderCancelEvent,
    TradeEvent,
    BookUpdateEvent
>;

struct Event {
    EventType type;
    uint64_t timestamp_ns;
    EventData data;
    
    Event() : type(EventType::OrderSubmit), timestamp_ns(0) {}
    Event(EventType t, uint64_t ts, EventData d) : type(t), timestamp_ns(ts), data(d) {}
};

}
