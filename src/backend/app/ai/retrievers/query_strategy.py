from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.logging import get_logger

logger = get_logger(__name__)


class QueryStrategy(ABC):
    @abstractmethod
    def build(self, refund_request) -> list[str]:
        ...


class SemanticQueryStrategy(QueryStrategy):
    def build(self, refund_request) -> list[str]:
        passenger = refund_request.passenger
        booking = refund_request.booking

        queries: list[str] = []

        route = f"{booking.route_origin} to {booking.route_destination}"
        name = passenger.full_name
        pnr = booking.pnr
        reason = booking.cancellation_reason
        fare_class = booking.fare_class
        fare_type = booking.fare_type
        airline = booking.airline or "airline"

        queries.append(
            f"Airline refund policy for passenger {name} on route {route} "
            f"due to {reason}. PNR {pnr}, fare class {fare_class}."
        )

        queries.append(
            f"Refund eligibility and cancellation policy for {fare_type} ticket "
            f"on {airline} route {route}. Passenger {name}, PNR {pnr}."
        )

        queries.append(
            f"Airline refund rules for cancelled booking {pnr}. "
            f"Reason: {reason}. Route: {route}. Fare class: {fare_class}."
        )

        logger.debug("semantic_queries_built", extra={"count": len(queries)})
        return queries
