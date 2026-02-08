#include "orderbook/matching_engine.hpp"
#include <iostream>
#include <cassert>

using namespace quantarena;

void test_limit_order_no_match() {
    MatchingEngine engine(0.01);
    
    Order buy_order(1, 100, Side::Buy, OrderType::Limit, 99.50, 10);
    auto result = engine.submit_order(buy_order);
    
    assert(!result.fully_matched);
    assert(result.fills.empty());
    
    Order sell_order(2, 101, Side::Sell, OrderType::Limit, 100.50, 10);
    result = engine.submit_order(sell_order);
    
    assert(!result.fully_matched);
    assert(result.fills.empty());
    
    assert(engine.get_orderbook().best_bid() == 99.50);
    assert(engine.get_orderbook().best_ask() == 100.50);
    
    std::cout << "test_limit_order_no_match: PASSED\n";
}

void test_engine_reset() {
    MatchingEngine engine(0.01);
    
    engine.submit_order(Order(1, 100, Side::Buy, OrderType::Limit, 99.50, 10));
    engine.submit_order(Order(2, 101, Side::Sell, OrderType::Limit, 100.50, 10));
    
    assert(engine.get_orderbook().total_orders() == 2);
    
    engine.reset();
    
    assert(engine.get_orderbook().total_orders() == 0);
    assert(engine.total_trades() == 0);
    
    std::cout << "test_engine_reset: PASSED\n";
}

void test_cancel_order() {
    MatchingEngine engine(0.01);
    
    engine.submit_order(Order(1, 100, Side::Buy, OrderType::Limit, 99.50, 10));
    assert(engine.get_orderbook().total_orders() == 1);
    
    bool cancelled = engine.cancel_order(1);
    assert(cancelled);
    assert(engine.get_orderbook().total_orders() == 0);
    
    std::cout << "test_cancel_order: PASSED\n";
}

int main() {
    test_limit_order_no_match();
    test_engine_reset();
    test_cancel_order();
    
    std::cout << "\nAll matching engine tests passed!\n";
    return 0;
}
