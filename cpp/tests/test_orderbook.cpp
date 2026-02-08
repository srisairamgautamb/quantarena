#include "orderbook/orderbook.hpp"
#include <iostream>
#include <cassert>

using namespace quantarena;

void test_add_and_cancel_order() {
    OrderBook book(0.01, 100);
    
    Order buy_order(1, 100, Side::Buy, OrderType::Limit, 99.50, 10);
    book.add_order(buy_order);
    
    assert(book.best_bid() == 99.50);
    assert(book.total_orders() == 1);
    
    Order sell_order(2, 101, Side::Sell, OrderType::Limit, 100.50, 20);
    book.add_order(sell_order);
    
    assert(book.best_ask() == 100.50);
    assert(book.total_orders() == 2);
    
    bool cancelled = book.cancel_order(1);
    assert(cancelled);
    assert(book.total_orders() == 1);
    
    std::cout << "test_add_and_cancel_order: PASSED\n";
}

void test_best_bid_ask() {
    OrderBook book(0.01, 100);
    
    book.add_order(Order(1, 100, Side::Buy, OrderType::Limit, 99.00, 10));
    book.add_order(Order(2, 100, Side::Buy, OrderType::Limit, 99.50, 10));
    book.add_order(Order(3, 100, Side::Buy, OrderType::Limit, 99.25, 10));
    
    assert(book.best_bid() == 99.50);
    
    book.add_order(Order(4, 101, Side::Sell, OrderType::Limit, 100.50, 10));
    book.add_order(Order(5, 101, Side::Sell, OrderType::Limit, 100.00, 10));
    book.add_order(Order(6, 101, Side::Sell, OrderType::Limit, 100.25, 10));
    
    assert(book.best_ask() == 100.00);
    
    double mid = book.mid_price();
    assert(mid > 99.7 && mid < 99.8);
    
    std::cout << "test_best_bid_ask: PASSED\n";
}

void test_snapshot() {
    OrderBook book(0.01, 100);
    
    book.add_order(Order(1, 100, Side::Buy, OrderType::Limit, 99.00, 10));
    book.add_order(Order(2, 100, Side::Buy, OrderType::Limit, 99.50, 20));
    book.add_order(Order(3, 101, Side::Sell, OrderType::Limit, 100.50, 15));
    
    auto snapshot = book.get_snapshot(5);
    
    assert(!snapshot.bids.empty());
    assert(!snapshot.asks.empty());
    assert(snapshot.best_bid == 99.50);
    assert(snapshot.best_ask == 100.50);
    
    std::cout << "test_snapshot: PASSED\n";
}

int main() {
    test_add_and_cancel_order();
    test_best_bid_ask();
    test_snapshot();
    
    std::cout << "\nAll orderbook tests passed!\n";
    return 0;
}
