"""crypto-tax CLI."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

import click

from .lots import Transaction, realize, summarize


@click.group()
def cli() -> None:
    """Crypto tax-lot calculator."""


@cli.command()
@click.argument("transactions_csv", type=click.Path(exists=True, path_type=Path))
@click.option("--method", type=click.Choice(["fifo", "lifo", "hifo"]), default="fifo", show_default=True)
@click.option("--out", type=click.Path(path_type=Path), required=True)
def compute(transactions_csv: Path, method: str, out: Path) -> None:
    """Compute realized gains from a transactions CSV.

    CSV columns required: timestamp (ISO), asset, action (buy|sell), quantity, price_usd
    """
    txs: list[Transaction] = []
    with transactions_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            txs.append(Transaction(
                timestamp=datetime.fromisoformat(row["timestamp"]),
                asset=row["asset"],
                action=row["action"],
                quantity=float(row["quantity"]),
                price_usd=float(row["price_usd"]),
            ))

    realized = realize(txs, method=method)
    summary = summarize(realized)

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["asset", "quantity", "acquired", "sold", "proceeds_usd", "cost_basis_usd", "gain_usd", "term"])
        for r in realized:
            w.writerow([r.asset, r.quantity, r.acquired.isoformat(), r.sold.isoformat(),
                        round(r.proceeds_usd, 2), round(r.cost_basis_usd, 2),
                        round(r.gain_usd, 2), "ST" if r.short_term else "LT"])

    click.echo(f"wrote {len(realized)} lot disposals to {out}")
    click.echo(f"Short-term gain: ${summary['short_term_gain_usd']:,.2f}")
    click.echo(f"Long-term gain:  ${summary['long_term_gain_usd']:,.2f}")
    click.echo(f"Total:           ${summary['total_gain_usd']:,.2f}")


if __name__ == "__main__":
    cli()
