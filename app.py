from flask import Flask, render_template
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

app = Flask(__name__)

COMPANIES = {
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corporation",
    "GOOGL": "Alphabet Inc.",
    "META": "Meta Platforms, Inc.",
    "JPM": "JPMorgan Chase & Co.",
    "GILD": "Gilead Sciences, Inc.",
    "PFE": "Pfizer Inc.",
    "JNJ": "Johnson & Johnson",
    "KO": "Coca-Cola Company",
    "PEP": "PepsiCo, Inc.",
    "BA": "Boeing Company",
    "C": "Citigroup Inc."
}

def next_monday():
    today = datetime.now()
    days_until_monday = (7 - today.weekday()) % 7
    if days_until_monday == 0:
        days_until_monday = 7
    return today + timedelta(days=days_until_monday)

def get_upcoming_earnings(start_date, end_date):
    earnings_list = []
    for ticker, company_name in COMPANIES.items():
        try:
            stock = yf.Ticker(ticker)
            earnings = stock.get_earnings_dates(limit=1)
            if earnings is None or earnings.empty:
                continue

            earnings_dt = pd.Timestamp(earnings.index[0]).tz_localize(None)

            if start_date <= earnings_dt <= end_date:
                earnings_list.append({
                    "ticker": ticker,
                    "company": company_name,
                    "date": earnings_dt.strftime("%Y-%m-%d")
                })
        except Exception:
            pass

    return sorted(earnings_list, key=lambda x: x["date"])

@app.route("/")
def index():
    start_date = next_monday()
    end_date = start_date + timedelta(days=6)
    earnings = get_upcoming_earnings(start_date, end_date)
    return render_template("index.html", earnings=earnings, start=start_date.date(), end=end_date.date())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
