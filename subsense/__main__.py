import argparse
from pathlib import Path

from .detector import detect
from .loader import load
from .report import to_html


def main() -> None:
    parser = argparse.ArgumentParser(prog="subsense", description="Find subscription leaks.")
    parser.add_argument("csv_file")
    parser.add_argument("--html", help="also write an HTML report")
    args = parser.parse_args()
    try:
        subs = detect(load(args.csv_file))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for s in subs:
        flag = f"  price up {s.price_change:.0f}" if s.price_change > 0 else ""
        print(f"{s.merchant:<14}{s.cycle:<9}{s.latest_amount:>9.2f}{flag}")
    print(f"Total per year: {sum(s.yearly_cost for s in subs):,.2f}")
    if args.html:
        Path(args.html).write_text(to_html(subs), encoding="utf-8")


if __name__ == "__main__":
    main()
