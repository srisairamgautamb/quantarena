#include "orderbook/orderbook.hpp"
#include <cmath>
#include <algorithm>

namespace quantarena {

OrderBook::OrderBook(double tick_size, int max_levels)
    : tick_size_(tick_size), max_levels_(max_levels) {}

double OrderBook::round_price(double price) const {
    return std::round(price / tick_size_) * tick_size_;
}

void OrderBook::add_order(const Order& order) {
    double price = round_price(order.price);
    
    if (order.side == Side::Buy) {
        auto& level = bids_[price];
        if (level.orders.empty()) {
            level.price = price;
        }
        level.add_order(order);
    } else {
        auto& level = asks_[price];
        if (level.orders.empty()) {
            level.price = price;
        }
        level.add_order(order);
    }
    
    order_map_[order.order_id] = {order.side, price};
}

bool OrderBook::cancel_order(uint64_t order_id) {
    auto it = order_map_.find(order_id);
    if (it == order_map_.end()) return false;
    
    auto [side, price] = it->second;
    
    if (side == Side::Buy) {
        auto level_it = bids_.find(price);
        if (level_it != bids_.end()) {
            auto& orders = level_it->second.orders;
            for (auto order_it = orders.begin(); order_it != orders.end(); ++order_it) {
                if (order_it->order_id == order_id) {
                    level_it->second.total_quantity -= order_it->remaining_quantity();
                    orders.erase(order_it);
                    if (orders.empty()) {
                        bids_.erase(level_it);
                    }
                    break;
                }
            }
        }
    } else {
        auto level_it = asks_.find(price);
        if (level_it != asks_.end()) {
            auto& orders = level_it->second.orders;
            for (auto order_it = orders.begin(); order_it != orders.end(); ++order_it) {
                if (order_it->order_id == order_id) {
                    level_it->second.total_quantity -= order_it->remaining_quantity();
                    orders.erase(order_it);
                    if (orders.empty()) {
                        asks_.erase(level_it);
                    }
                    break;
                }
            }
        }
    }
    
    order_map_.erase(it);
    return true;
}

bool OrderBook::modify_order(uint64_t order_id, int64_t new_quantity) {
    cancel_order(order_id);
    return true;
}

std::optional<Order> OrderBook::get_order(uint64_t order_id) const {
    auto it = order_map_.find(order_id);
    if (it == order_map_.end()) return std::nullopt;
    
    auto [side, price] = it->second;
    
    if (side == Side::Buy) {
        auto level_it = bids_.find(price);
        if (level_it != bids_.end()) {
            for (const auto& order : level_it->second.orders) {
                if (order.order_id == order_id) return order;
            }
        }
    } else {
        auto level_it = asks_.find(price);
        if (level_it != asks_.end()) {
            for (const auto& order : level_it->second.orders) {
                if (order.order_id == order_id) return order;
            }
        }
    }
    
    return std::nullopt;
}

double OrderBook::best_bid() const {
    if (bids_.empty()) return 0.0;
    return bids_.begin()->first;
}

double OrderBook::best_ask() const {
    if (asks_.empty()) return 0.0;
    return asks_.begin()->first;
}

double OrderBook::mid_price() const {
    double bb = best_bid();
    double ba = best_ask();
    if (bb == 0.0 || ba == 0.0) return 0.0;
    return (bb + ba) / 2.0;
}

double OrderBook::spread() const {
    double bb = best_bid();
    double ba = best_ask();
    if (bb == 0.0 || ba == 0.0) return 0.0;
    return ba - bb;
}

int64_t OrderBook::bid_volume_at(double price) const {
    auto it = bids_.find(round_price(price));
    if (it == bids_.end()) return 0;
    return it->second.total_quantity;
}

int64_t OrderBook::ask_volume_at(double price) const {
    auto it = asks_.find(round_price(price));
    if (it == asks_.end()) return 0;
    return it->second.total_quantity;
}

int64_t OrderBook::total_bid_volume() const {
    int64_t total = 0;
    for (const auto& [price, level] : bids_) {
        total += level.total_quantity;
    }
    return total;
}

int64_t OrderBook::total_ask_volume() const {
    int64_t total = 0;
    for (const auto& [price, level] : asks_) {
        total += level.total_quantity;
    }
    return total;
}

BookSnapshot OrderBook::get_snapshot(int depth) const {
    BookSnapshot snapshot;
    
    int count = 0;
    for (const auto& [price, level] : bids_) {
        if (count >= depth) break;
        snapshot.bids.emplace_back(price, level.total_quantity);
        ++count;
    }
    
    count = 0;
    for (const auto& [price, level] : asks_) {
        if (count >= depth) break;
        snapshot.asks.emplace_back(price, level.total_quantity);
        ++count;
    }
    
    snapshot.best_bid = best_bid();
    snapshot.best_ask = best_ask();
    snapshot.mid_price = mid_price();
    snapshot.spread = spread();
    snapshot.timestamp_ns = static_cast<uint64_t>(
        std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::high_resolution_clock::now().time_since_epoch()
        ).count()
    );
    
    return snapshot;
}

void OrderBook::clear() {
    bids_.clear();
    asks_.clear();
    order_map_.clear();
}

void OrderBook::remove_empty_levels() {
    for (auto it = bids_.begin(); it != bids_.end();) {
        if (it->second.empty()) {
            it = bids_.erase(it);
        } else {
            ++it;
        }
    }
    
    for (auto it = asks_.begin(); it != asks_.end();) {
        if (it->second.empty()) {
            it = asks_.erase(it);
        } else {
            ++it;
        }
    }
}

}
