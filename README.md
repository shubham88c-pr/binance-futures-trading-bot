# 🤖 Binance Futures Testnet Trading Bot

A simple, clean Python trading bot for Binance Futures Testnet (USDT-M).

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API wrapper (REST calls)
│   ├── orders.py          # Order placement + formatting
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logger setup
│   └── cli.py             # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log    # Auto-created on first run
└── main.py
├── .env.example           # API keys template
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Steps

### 1. Get Testnet API Keys
1. Go to: https://testnet.binancefuture.com
2. Sign up / log in
3. Click your profile → **API Key Management**
4. Generate new key pair and copy them

### 2. Clone / Download the project
```bash
git clone <your-repo-url>
cd trading_bot
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create your `.env` file
```bash
cp .env.example .env
```
Open `.env` and fill in your keys:
```
BINANCE_API_KEY=your_actual_key_here
BINANCE_API_SECRET=your_actual_secret_here
```

---

## 🚀 How to Run

### MARKET Order (Buy)
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### MARKET Order (Sell)
```bash
python -m bot.cli --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

### LIMIT Order (Sell)
```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

### LIMIT Order (Buy)
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000
```



---

## 📋 Sample Output

```
=============================================
         ORDER REQUEST SUMMARY
=============================================
  Symbol     : BTCUSDT
  Side       : BUY
  Order Type : MARKET
  Quantity   : 0.01
=============================================

Order place karna hai? (yes/no): yes

=============================================
         ORDER RESPONSE
=============================================
  Order ID   : 3256489
  Status     : FILLED
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
  Executed   : 0.01
  Avg Price  : 42350.10
=============================================
  ✅  Order successfully placed!
=============================================
```

---

## 📝 Assumptions

- Only Binance Futures **Testnet** (USDT-M) is supported — not real mainnet
- Minimum quantity per symbol depends on Binance rules (e.g., BTC min = 0.001)
- `GTC` (Good Till Cancelled) is the default time-in-force for LIMIT orders
- API keys are stored in `.env` file (never hardcoded)
- No real trading / real money involved

---

## 🔒 Security Note

- Never commit your `.env` file to GitHub
- `.env` is listed in `.gitignore` automatically
- Only use testnet keys here — no real money risk

---

## 📦 Requirements

```
requests==2.31.0
python-dotenv==1.0.0
```

Python 3.8+ required.
