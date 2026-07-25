from unittest.mock import MagicMock

from app.ai.retrievers.query_strategy import SemanticQueryStrategy


def test_semantic_query_strategy_builds_three_queries():
    strategy = SemanticQueryStrategy()

    refund = MagicMock()
    passenger = MagicMock()
    passenger.full_name = "John Doe"
    booking = MagicMock()
    booking.route_origin = "JFK"
    booking.route_destination = "LAX"
    booking.pnr = "ABC123"
    booking.cancellation_reason = "Change of plans"
    booking.fare_class = "Economy"
    booking.fare_type = "Standard"
    booking.airline = "Delta"
    refund.passenger = passenger
    refund.booking = booking

    queries = strategy.build(refund)

    assert len(queries) == 3
    assert all(isinstance(q, str) for q in queries)
    assert "John Doe" in queries[0]
    assert "JFK" in queries[0]
    assert "ABC123" in queries[1]
    assert "Delta" in queries[1]


def test_semantic_query_strategy_with_missing_airline():
    strategy = SemanticQueryStrategy()

    refund = MagicMock()
    passenger = MagicMock()
    passenger.full_name = "Jane Doe"
    booking = MagicMock()
    booking.route_origin = "LHR"
    booking.route_destination = "DXB"
    booking.pnr = "XYZ789"
    booking.cancellation_reason = "Medical emergency"
    booking.fare_class = "Business"
    booking.fare_type = "Flexible"
    booking.airline = None
    refund.passenger = passenger
    refund.booking = booking

    queries = strategy.build(refund)

    assert len(queries) == 3
    assert "airline" in queries[1].lower()
