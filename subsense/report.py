"""Build a standalone HTML report."""
from html import escape

from .detector import Subscription


def to_html(subs: list[Subscription]) -> str:
    total = sum(s.yearly_cost for s in subs)
    rows = "".join(
        f"<tr><td>{escape(s.merchant)}</td><td>{s.cycle}</td>"
        f"<td>{s.latest_amount:,.2f}</td><td>{s.yearly_cost:,.2f}</td>"
        f"<td>{s.price_change:+,.2f}</td><td>{s.next_due}</td></tr>"
        for s in subs
    )
    return (
        "<!doctype html><meta charset='utf-8'><title>SubSense report</title>"
        "<style>body{font-family:sans-serif;margin:2rem}td,th{padding:8px 14px;"
        "border-bottom:1px solid #ddd;text-align:left}</style>"
        f"<h1>Yearly subscription cost: {total:,.2f}</h1>"
        "<table><tr><th>Merchant</th><th>Cycle</th><th>Latest</th>"
        "<th>Per year</th><th>Price change</th><th>Next due</th></tr>"
        f"{rows}</table>"
    )
