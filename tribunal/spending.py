"""Allows or refuses every call before it is made."""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal

MILLION = Decimal(1_000_000)


class SpendingRefused(Exception):
    """The call could pass a limit, so it is not made."""


@dataclass(frozen=True)
class Price:
    """US dollars for each million tokens."""

    input: Decimal
    output: Decimal


@dataclass(frozen=True)
class Limits:
    max_output_tokens: int
    run_limit: Decimal
    project_cap: Decimal


class SpendingGuard:
    def __init__(self, prices: Mapping[str, Price], limits: Limits, spent_before: Decimal) -> None:
        self.prices = prices
        self.limits = limits
        self.spent_before = spent_before
        self.spent_in_run = Decimal(0)

    def reserve(self, model: str, input_bytes: int) -> Decimal:
        """Reserves the highest possible cost. A token is at least 1 byte, so bytes are safe."""
        price = self.prices.get(model)
        if price is None:
            raise SpendingRefused(f"No price is configured for the model {model}.")
        highest = (
            input_bytes * price.input + self.limits.max_output_tokens * price.output
        ) / MILLION
        in_run = self.spent_in_run + highest
        if in_run > self.limits.run_limit:
            raise SpendingRefused("The next call could pass the cost limit of the run.")
        if self.spent_before + in_run > self.limits.project_cap:
            raise SpendingRefused("The next call could pass the spending cap of the project.")
        self.spent_in_run = in_run
        return highest

    def settle(self, reserved: Decimal, actual: Decimal | None) -> Decimal:
        """Replaces the reserved cost by the real one. An unknown cost stays at its highest."""
        cost = reserved if actual is None else actual
        self.spent_in_run += cost - reserved
        return cost
