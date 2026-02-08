#pragma once

#include "order.hpp"
#include <map>
#include <unordered_map>
#include <list>
#include <vector>
#include <optional>
#include <functional>

namespace quantarena {

struct PriceLevel {
    double price;
    int64_t total_quantity;
    std::list<Order> orders;
    
    PriceLevel() : price(0.0), total_quantity(0) {}
    explicit PriceLevel(double p) : price(p), total_quantity(0) {}
    
    void add_order(const Order& order) {
        orders.push_back(order);
        total_quantity += order.remaining_quantity();
    }
    
    std::optional<Order> remove_front() {
        if (orders.empty()) return std::nullopt;
        Order order = orders.front();
        orders.pop_front();
        total_quantity -= order.remaining_quantity();
        return order;
    }
    
    bool empty() const { return orders.empty(); }
    size_t order_count() const { return orders.size(); }
};

struct BookSnapshot {
    std::vector<std::pair<double, int64_t>> bids;
    std::vector<std::pair<double, int64_t>> asks;
    double best_bid;
    double best_ask;
    double mid_price;
    double spread;
    uint64_t timestamp_ns;
};

class OrderBook {
public:
    OrderBook(double tick_size = 0.01, int max_levels = 100);
    
    void add_order(const Order& order);
    bool cancel_order(uint64_t order_id);
    bool modify_order(uint64_t order_id, int64_t new_quantity);
    
    std::optional<Order> get_order(uint64_t order_id) const;
    
    double best_bid() const;
    double best_ask() const;
    double mid_price() const;
    double spread() const;
    
    int64_t bid_volume_at(double price) const;
    int64_t ask_volume_at(double price) const;
    int64_t total_bid_volume() const;
    int64_t total_ask_volume() const;
    
    BookSnapshot get_snapshot(int depth = 10) const;
    
    size_t bid_levels() const { return bids_.size(); }
    size_t ask_levels() const { return asks_.size(); }
    size_t total_orders() const { return order_map_.size(); }
    
    void clear();

private:
    using BidMap = std::map<double, PriceLevel, std::greater<double>>;
    using AskMap = std::map<double, PriceLevel, std::less<double>>;
    
    BidMap bids_;
    AskMap asks_;
    std::unordered_map<uint64_t, std::pair<Side, double>> order_map_;
    
    double tick_size_;
    int max_levels_;
    
    double round_price(double price) const;
    void remove_empty_levels();
};

}
