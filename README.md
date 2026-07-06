# Binance Futures Testnet Trading Bot

A small CLI application to place **MARKET** and **LIMIT** orders (BUY/SELL)
on **Binance Futures Testnet (USDT-M)**, with input validation, structured
code, and logging of every request/response/error.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance API client wrapper (testnet-pinned)
    orders.py          # Order placement + response formatting
    validators.py       # CLI input validation
    logging_config.py   # Logging setup (file + console)
  cli.py                # CLI entry point (argparse)
  README.md
  requirements.txt
  trading_bot.log       # created at runtime
```

## Setup

1. **Create a Binance Futures Testnet account**
   - Go to https://testnet.binancefuture.com
   - Log in with a GitHub account (this is how the testnet handles auth).

2. **Generate API credentials**
   - On the testnet site, go to the API Key section and generate a key/secret.

3. **Install dependencies**
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Set your credentials as environment variables**
   ```bash
   export BINANCE_API_KEY="your_testnet_api_key"
   export BINANCE_API_SECRET="your_testnet_api_secret"
   ```
   (On Windows PowerShell: `$env:BINANCE_API_KEY="..."`)

## Running the Bot

**Market order (BUY):**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order (SELL):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

Sample output:
```
=== Order Request Summary ===
Symbol:   BTCUSDT
Side:     BUY
Type:     MARKET
Quantity: 0.01
==============================

=== Order Response ===
Order ID:     123456789
Status:       FILLED
Executed Qty: 0.01
Avg Price:    64890.10
=======================

✅ Order placed successfully.
```

All requests, responses, and errors are also written to `trading_bot.log`
in the project root (see that file for real request/response entries from
MARKET and LIMIT test orders).

## Error Handling

The CLI handles, without crashing:
- **Invalid input** — bad symbol format, invalid side/type, non-numeric or
  non-positive quantity/price, missing price on a LIMIT order.
- **API errors** — e.g. invalid symbol on the exchange, insufficient
  testnet balance, bad precision — surfaced via `BinanceAPIException`.
- **Network failures** — timeouts/connection errors are caught and logged,
  and the CLI exits with a clear failure message instead of a stack trace.

## Assumptions

- Only USDT-M Futures (not COIN-M) is in scope, per the task.
- LIMIT orders use `timeInForce=GTC` (Good-Til-Cancelled) since the task
  didn't specify a time-in-force policy.
- Credentials are read from environment variables rather than a config
  file or CLI flags, to avoid secrets ending up in shell history or logs.
- Quantity/price precision (step size, tick size) is assumed to already
  match the symbol's exchange filters; the bot does not auto-round these,
  since Binance will reject out-of-precision values with a clear API error
  that gets logged.
- No persistent order tracking/database is implemented — this is a
  stateless "submit and report" CLI tool per the task scope.

## Bonus Ideas (not implemented, noted for future work)

- Additional order type (Stop-Limit / OCO / TWAP / Grid).
- Interactive CLI mode (prompts instead of only flags) for a friendlier UX.
