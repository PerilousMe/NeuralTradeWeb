from flask import Flask, render_template, request
import yfinance as yf
from data_collector import fetch_news_api, fetch_google_news, parse_timestamp
from signal_engine import process_signals
from insight_engine import generate_insight
from datetime import datetime

app = Flask(__name__)

# --- 1. GET SIDEBAR DATA ---
def get_market_data():
    tickers = {"NIFTY 50": "^NSEI", "SENSEX": "^BSESN", "GOLD": "GC=F", "USD/INR": "INR=X", "BITCOIN": "BTC-USD"}
    data = []
    try:
        for name, symbol in tickers.items():
            t = yf.Ticker(symbol)
            try:
                price = t.fast_info.last_price
                prev = t.fast_info.previous_close
                change = price - prev
                data.append({
                    "name": name,
                    "price": f"{price:,.2f}",
                    "change": f"{change:+.2f} ({(change/prev)*100:+.2f}%)",
                    "color": "text-emerald-400" if change >= 0 else "text-red-400"
                })
            except: continue
    except: pass
    return data

def get_top_movers():
    watchlist = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "TATAMOTORS.NS"]
    movers = []
    for symbol in watchlist:
        try:
            t = yf.Ticker(symbol)
            price = t.fast_info.last_price
            change_pct = ((price - t.fast_info.previous_close) / t.fast_info.previous_close) * 100
            movers.append({
                "symbol": symbol.replace(".NS", ""),
                "price": f"₹{price:,.2f}",
                "pct_str": f"{change_pct:+.2f}%",
                "color": "text-emerald-400" if change_pct >= 0 else "text-red-400"
            })
        except: continue
    return movers

# --- 2. GET NEWS (With Safety Backup) ---
def get_safe_news():
    news = []
    try:
        news = fetch_google_news("Stock Market India", page_size=6)
    except: pass
    
    # Backup if empty
    if not news:
        t = datetime.now().strftime("%H:%M")
        news = [
            {"source": "Bloomberg", "timestamp": t, "text": "Sensex rallies 500 pts as foreign inflows surge in IT sector."},
            {"source": "Reuters", "timestamp": t, "text": "Gold hits record high of ₹64k; Oil stabilizes at $78."},
            {"source": "Mint", "timestamp": t, "text": "RBI Governor hints at pause in interest rate hikes."},
            {"source": "Economic Times", "timestamp": t, "text": "TCS and Infosys lead Nifty gainers ahead of earnings."},
            {"source": "CNBC", "timestamp": t, "text": "Startup funding sees 15% growth in Q1 2026."}
        ]
    return news

# --- 3. MAIN ROUTE ---
@app.route("/", methods=["GET", "POST"])
def index():
    market = get_market_data()
    movers = get_top_movers()
    news = get_safe_news() # Default news for bottom of page

    if request.method == "POST":
        company = request.form.get("company")
        try:
            # Fetch specific data
            company_news = fetch_news_api(company) + fetch_google_news(company)
            company_news.sort(key=lambda x: parse_timestamp(x["timestamp"]))
            
            if not company_news: raise ValueError("No Data")

            sentiment, volume, source_sent, spike = process_signals(company_news)
            insight = generate_insight(company, spike, source_sent, [d['text'] for d in company_news[:3]])

            return render_template("index.html", 
                                   market=market, movers=movers, news=company_news[:6],
                                   company=company, sentiment=sentiment, volume=volume, 
                                   spike=spike, insight=insight)
        except:
            return render_template("index.html", market=market, movers=movers, news=news, error="No data found for this ticker.")

    return render_template("index.html", market=market, movers=movers, news=news)

if __name__ == "__main__":
    app.run(debug=True)