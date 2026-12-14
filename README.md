# SubSense: subscription leak detector

Finds forgotten recurring payments in a bank statement, flags price increases
and estimates yearly cost. Runs locally, so statement data never leaves your computer.

## Run (Python 3.10+, no installs)
    python -m subsense data/sample.csv --html report.html
    python -m unittest

The CSV supports common bank headers such as `date`/`Transaction Date`,
`description`/`Narration`, and `amount`/`Debit Amount`. Dates support
YYYY-MM-DD and common DD/MM/YYYY, DD-MM-YYYY, MM/DD/YYYY, and DD Mon YYYY formats.
The included data is made up.

## How it works
1. `loader.py` cleans noisy descriptions into merchant names.
2. `detector.py` groups by merchant and checks the median gap between payments,
   how regular the gaps are, and whether amounts stay within 35% of the median.
   Similar merchant names are merged using the first spelling seen.
3. `report.py` writes an HTML summary.

## Limitations
- Needs at least 3 payments, so a yearly plan needs 3 years of data.
- A large price jump (over 35% from the median) can hide a subscription.
