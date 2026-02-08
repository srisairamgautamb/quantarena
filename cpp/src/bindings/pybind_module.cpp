#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <pybind11/functional.h>
#include "orderbook/order.hpp"
#include "orderbook/orderbook.hpp"
#include "orderbook/matching_engine.hpp"
#include "market/market.hpp"

namespace py = pybind11;

PYBIND11_MODULE(quantarena_cpp, m) {
    m.doc() = "QuantArena C++ core library";
    
    py::enum_<quantarena::Side>(m, "Side")
        .value("Buy", quantarena::Side::Buy)
        .value("Sell", quantarena::Side::Sell);
    
    py::enum_<quantarena::OrderType>(m, "OrderType")
        .value("Limit", quantarena::OrderType::Limit)
        .value("Market", quantarena::OrderType::Market)
        .value("Cancel", quantarena::OrderType::Cancel);
    
    py::enum_<quantarena::OrderStatus>(m, "OrderStatus")
        .value("New", quantarena::OrderStatus::New)
        .value("PartiallyFilled", quantarena::OrderStatus::PartiallyFilled)
        .value("Filled", quantarena::OrderStatus::Filled)
        .value("Cancelled", quantarena::OrderStatus::Cancelled)
        .value("Rejected", quantarena::OrderStatus::Rejected);
    
    py::class_<quantarena::Order>(m, "Order")
        .def(py::init<>())
        .def(py::init<uint64_t, uint64_t, quantarena::Side, quantarena::OrderType, double, int64_t>())
        .def_readwrite("order_id", &quantarena::Order::order_id)
        .def_readwrite("agent_id", &quantarena::Order::agent_id)
        .def_readwrite("side", &quantarena::Order::side)
        .def_readwrite("type", &quantarena::Order::type)
        .def_readwrite("status", &quantarena::Order::status)
        .def_readwrite("price", &quantarena::Order::price)
        .def_readwrite("quantity", &quantarena::Order::quantity)
        .def_readwrite("filled_quantity", &quantarena::Order::filled_quantity)
        .def("remaining_quantity", &quantarena::Order::remaining_quantity)
        .def("is_filled", &quantarena::Order::is_filled)
        .def("is_active", &quantarena::Order::is_active);
    
    py::class_<quantarena::Fill>(m, "Fill")
        .def(py::init<>())
        .def_readonly("fill_id", &quantarena::Fill::fill_id)
        .def_readonly("buy_order_id", &quantarena::Fill::buy_order_id)
        .def_readonly("sell_order_id", &quantarena::Fill::sell_order_id)
        .def_readonly("buy_agent_id", &quantarena::Fill::buy_agent_id)
        .def_readonly("sell_agent_id", &quantarena::Fill::sell_agent_id)
        .def_readonly("price", &quantarena::Fill::price)
        .def_readonly("quantity", &quantarena::Fill::quantity);
    
    py::class_<quantarena::BookSnapshot>(m, "BookSnapshot")
        .def_readonly("bids", &quantarena::BookSnapshot::bids)
        .def_readonly("asks", &quantarena::BookSnapshot::asks)
        .def_readonly("best_bid", &quantarena::BookSnapshot::best_bid)
        .def_readonly("best_ask", &quantarena::BookSnapshot::best_ask)
        .def_readonly("mid_price", &quantarena::BookSnapshot::mid_price)
        .def_readonly("spread", &quantarena::BookSnapshot::spread);
    
    py::class_<quantarena::OrderBook>(m, "OrderBook")
        .def(py::init<double, int>(), py::arg("tick_size") = 0.01, py::arg("max_levels") = 100)
        .def("add_order", &quantarena::OrderBook::add_order)
        .def("cancel_order", &quantarena::OrderBook::cancel_order)
        .def("best_bid", &quantarena::OrderBook::best_bid)
        .def("best_ask", &quantarena::OrderBook::best_ask)
        .def("mid_price", &quantarena::OrderBook::mid_price)
        .def("spread", &quantarena::OrderBook::spread)
        .def("get_snapshot", &quantarena::OrderBook::get_snapshot, py::arg("depth") = 10)
        .def("total_orders", &quantarena::OrderBook::total_orders)
        .def("clear", &quantarena::OrderBook::clear);
    
    py::class_<quantarena::MatchResult>(m, "MatchResult")
        .def_readonly("fills", &quantarena::MatchResult::fills)
        .def_readonly("remaining_order", &quantarena::MatchResult::remaining_order)
        .def_readonly("fully_matched", &quantarena::MatchResult::fully_matched);
    
    py::class_<quantarena::MatchingEngine>(m, "MatchingEngine")
        .def(py::init<double>(), py::arg("tick_size") = 0.01)
        .def("submit_order", &quantarena::MatchingEngine::submit_order)
        .def("cancel_order", &quantarena::MatchingEngine::cancel_order)
        .def("get_orderbook", py::overload_cast<>(&quantarena::MatchingEngine::get_orderbook), py::return_value_policy::reference)
        .def("last_trade_price", &quantarena::MatchingEngine::last_trade_price)
        .def("total_volume", &quantarena::MatchingEngine::total_volume)
        .def("total_trades", &quantarena::MatchingEngine::total_trades)
        .def("reset", &quantarena::MatchingEngine::reset);
    
    py::class_<quantarena::AgentState>(m, "AgentState")
        .def_readonly("agent_id", &quantarena::AgentState::agent_id)
        .def_readonly("position", &quantarena::AgentState::position)
        .def_readonly("cash", &quantarena::AgentState::cash)
        .def_readonly("pnl", &quantarena::AgentState::pnl)
        .def_readonly("orders_submitted", &quantarena::AgentState::orders_submitted)
        .def_readonly("orders_filled", &quantarena::AgentState::orders_filled);
    
    py::class_<quantarena::MarketConfig>(m, "MarketConfig")
        .def(py::init<>())
        .def_readwrite("initial_price", &quantarena::MarketConfig::initial_price)
        .def_readwrite("tick_size", &quantarena::MarketConfig::tick_size)
        .def_readwrite("max_order_size", &quantarena::MarketConfig::max_order_size)
        .def_readwrite("max_position", &quantarena::MarketConfig::max_position);
    
    py::class_<quantarena::Market>(m, "Market")
        .def(py::init<const quantarena::MarketConfig&>())
        .def("submit_order", &quantarena::Market::submit_order)
        .def("cancel_order", &quantarena::Market::cancel_order)
        .def("register_agent", &quantarena::Market::register_agent)
        .def("get_agent_state", &quantarena::Market::get_agent_state)
        .def("current_price", &quantarena::Market::current_price)
        .def("current_step", &quantarena::Market::current_step)
        .def("step", &quantarena::Market::step)
        .def("reset", &quantarena::Market::reset);
}
