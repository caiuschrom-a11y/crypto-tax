"""FIFO / LIFO / HIFO cost-basis matching.

Input: a list of crypto transactions with (timestamp, asset, action, quantity, price_usd).
Output: realized gains/losses split into short-term (≤365 days) and long-term.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal


@dataclass
class Lot:
    acquired: date
    quantity: float
    cost_per_unit_usd: float
    asset: str


@dataclass
class RealizedGain:
    asset: str
    quantity: float
    proceeds_usd: float
    cost_basis_usd: float
    acquired: date
    sold: date
    short_term: bool

    @property
    def gain_usd(self) -> float:
        return self.proceeds_usd - self.cost_basis_usd


@dataclass
class Transaction:
    timestamp: datetime
    asset: str
    action: Literal["buy", "sell"]
    quantity: float
    price_usd: float


def realize(txs: list[Transaction], *, method: Literal["fifo", "lifo", "hifo"] = "fifo") -> list[RealizedGain]:
    txs = sorted(txs, key=lambda t: t.timestamp)
    inventory: dict[str, deque[Lot]] = {}
    realized: list[RealizedGain] = []

    for tx in txs:
        if tx.action == "buy":
            lot = Lot(acquired=tx.timestamp.date(), quantity=tx.quantity,
                       cost_per_unit_usd=tx.price_usd, asset=tx.asset)
            inventory.setdefault(tx.asset, deque()).append(lot)
        elif tx.action == "sell":
            qty_to_sell = tx.quantity
            asset_lots = inventory.setdefault(tx.asset, deque())
            if method == "lifo":
                asset_lots = deque(reversed(list(asset_lots)))
                inventory[tx.asset] = asset_lots
            elif method == "hifo":
                asset_lots = deque(sorted(asset_lots, key=lambda l: -l.cost_per_unit_usd))
                inventory[tx.asset] = asset_lots

            while qty_to_sell > 0 and asset_lots:
                lot = asset_lots[0]
                take = min(qty_to_sell, lot.quantity)
                proceeds = take * tx.price_usd
                cost = take * lot.cost_per_unit_usd
                holding_days = (tx.timestamp.date() - lot.acquired).days
                realized.append(RealizedGain(
                    asset=tx.asset, quantity=take, proceeds_usd=proceeds,
                    cost_basis_usd=cost, acquired=lot.acquired,
                    sold=tx.timestamp.date(), short_term=holding_days <= 365,
                ))
                lot.quantity -= take
                qty_to_sell -= take
                if lot.quantity <= 1e-12:
                    asset_lots.popleft()

            # restore FIFO order if we mutated
            if method != "fifo":
                inventory[tx.asset] = deque(sorted(asset_lots, key=lambda l: l.acquired))

    return realized


def summarize(realized: list[RealizedGain]) -> dict:
    short_g = sum(r.gain_usd for r in realized if r.short_term)
    long_g = sum(r.gain_usd for r in realized if not r.short_term)
    return {
        "short_term_gain_usd": round(short_g, 2),
        "long_term_gain_usd": round(long_g, 2),
        "total_gain_usd": round(short_g + long_g, 2),
        "transaction_count": len(realized),
    }
