# Trading Bot IBKR

Rule-based trading bot for Interactive Brokers.

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/nicolasteissier/trading-bot-ibkr.git
cd trading-bot-ibkr
```

### 2. Create and activate the virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your environment
```bash
cp .env.example .env
```

### 5. Run the bot
In main() of trading_bot.py, select stocks to trade, window_size and data_frequency. 
```bash
# From the root directory
python trading_bot.py
```

### Every time you open a new terminal, activate the virtual environment
```bash
source .venv/bin/activate
export PYTHONPATH=src
```

