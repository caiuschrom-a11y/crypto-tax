# crypto-tax

Crypto tax-lot calculator (FIFO/LIFO/HIFO). Reads a transactions CSV
from any exchange, computes realized gains/losses, emits IRS Form 8949
line items.

⚠️ NOT tax advice. Output is a CPA-friendly worksheet, not a final return.

## Pricing

- $49 one-shot computation per tax year (per wallet/account)
- $99 multi-account bundle
- $499/yr CPA license (unlimited clients)

vs CoinTracker / Koinly / TaxBit ($99-499/yr per user).

## Run

```powershell
cd C:\openclaw-products\crypto-tax
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

# CSV columns: timestamp,asset,action,quantity,price_usd
cryptotax compute transactions-2025.csv --method hifo --out 8949-2025.csv
```

## Roadmap
- [ ] Direct exchange API ingestion (Coinbase, Kraken, Binance.US)
- [ ] Wallet on-chain ingestion (Etherscan, Solana)
- [ ] Form 8949 PDF generation
- [ ] Wash-sale detection (now applicable to crypto under future regs)
- [ ] DeFi loan/yield-farming events
