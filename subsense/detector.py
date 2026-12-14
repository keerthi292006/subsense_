"""Find recurring charges using the gaps between payments."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from difflib import SequenceMatcher
from statistics import median

from .loader import Transaction

# name: (shortest gap, longest gap, payments per year)
CYCLES = {"weekly": (6, 8, 52), "monthly": (27, 33, 12), "yearly": (355, 375, 1)}
MERCHANT_SIMILARITY = 0.82


@dataclass
class Subscription:
    merchant: str
    cycle: str
    latest_amount: float
    yearly_cost: float
    price_change: float
    next_due: date


def _similar_merchants(left: str, right: str) -> bool:
    shorter, longer = sorted((left, right), key=len)
    if longer.startswith(shorter) or left == right:
        return True
    return SequenceMatcher(None, left, right).ratio() >= MERCHANT_SIMILARITY


def merge_similar_merchants(transactions: list[Transaction]) -> list[Transaction]:
    """Replace similar merchant names with the first spelling seen."""
    representatives: dict[str, str] = {}

    merged = []
    for item in transactions:
        canonical = item.merchant
        for known in representatives:
            if _similar_merchants(item.merchant, known):
                canonical = representatives[known]
                break

        if canonical == item.merchant:
            representatives[item.merchant] = item.merchant

        merged.append(Transaction(item.day, canonical, item.amount))
    return merged


def detect(transactions: list[Transaction], min_payments: int = 3) -> list[Subscription]:
    groups = defaultdict(list)
    for item in merge_similar_merchants(transactions):
        groups[item.merchant].append(item)

    found = []
    for merchant, items in groups.items():
        if len(items) < min_payments:
            continue
        items.sort(key=lambda t: t.day)
        gaps = [(b.day - a.day).days for a, b in zip(items, items[1:])]
        typical = median(gaps)
        for cycle, (low, high, per_year) in CYCLES.items():
            regular = sum(low <= g <= high for g in gaps) / len(gaps)
            amounts = [t.amount for t in items]
            middle = median(amounts)
            steady = all(abs(a - middle) <= 0.35 * middle for a in amounts)
            if low <= typical <= high and regular >= 0.75 and steady:
                latest = amounts[-1]
                found.append(Subscription(
                    merchant, cycle, latest, latest * per_year,
                    round(latest - amounts[0], 2),
                    items[-1].day + timedelta(days=round(typical)),
                ))
    return sorted(found, key=lambda s: s.yearly_cost, reverse=True)
