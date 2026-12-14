"""Read bank statement CSVs and clean merchant names."""
import csv
import re
from dataclasses import dataclass
from datetime import date, datetime

NOISE = {"UPI", "POS", "ACH", "AUTOPAY", "PAYMENT", "PVT", "LTD", "INDIA", "COM"}
HEADER_ALIASES = {
    "date": {"date", "transactiondate", "posteddate", "postingdate", "valuedate"},
    "description": {"description", "merchant", "narration", "details", "particulars"},
    "amount": {"amount", "debit", "debitamount", "transactionamount"},
}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%d %b %Y")


@dataclass(frozen=True)
class Transaction:
    day: date
    merchant: str
    amount: float


def _normalise_header(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def _resolve_header(fieldnames: list[str]) -> dict[str, str]:
    resolved = {}
    normalised = {_normalise_header(name): name for name in fieldnames}
    for logical_name, aliases in HEADER_ALIASES.items():
        for alias in aliases:
            alias_normalised = _normalise_header(alias)
            if alias_normalised in normalised:
                resolved[logical_name] = normalised[alias_normalised]
                break
    missing = set(HEADER_ALIASES) - set(resolved)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")
    return resolved


def _parse_date(value: str) -> date:
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), date_format).date()
        except ValueError:
            pass
    raise ValueError(f"Unsupported date: {value}")


def _parse_amount(value: str) -> float:
    text = value.strip().replace(",", "")
    negative = text.startswith("(") and text.endswith(")")
    text = re.sub(r"[^\d.-]", "", text)
    amount = float(text)
    return -amount if negative else amount


def clean_merchant(description: str) -> str:
    """'UPI-NETFLIX.COM 88231' -> 'NETFLIX'."""
    words = re.findall(r"[A-Z]+", description.upper())
    kept = [w for w in words if w not in NOISE and len(w) > 1]
    return " ".join(kept) or "UNKNOWN"


def load(path: str) -> list[Transaction]:
    """Read common bank CSV headers and date formats."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV has no header row")
        columns = _resolve_header(reader.fieldnames)
        for line, row in enumerate(reader, start=2):
            try:
                day = _parse_date(row[columns["date"]])
                amount = _parse_amount(row[columns["amount"]])
                merchant = clean_merchant(row[columns["description"]])
            except (KeyError, ValueError, TypeError, AttributeError) as error:
                raise ValueError(f"Bad row at line {line}: {error}") from error
            if amount > 0:
                rows.append(Transaction(day, merchant, amount))
    return rows
