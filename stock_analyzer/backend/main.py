import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import random
import traceback
import yfinance as yf
import google.generativeai as genai
from dotenv import load_dotenv

# Triggering reload to fetch API key
# Load API keys from .env
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# DATABASE SETUP
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# MODELS
class Stock(Base):
    __tablename__ = "stocks"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True)
    name = Column(String)
    sector = Column(String)
    country = Column(String)
    market_cap = Column(Float)
    current_price = Column(Float)
    historical_behavior = Column(Text)
    
    price_history = relationship("StockPrice", back_populates="stock")
    news_events = relationship("NewsEvent", back_populates="stock")
    ai_insights = relationship("AIInsight", back_populates="stock")

class StockPrice(Base):
    __tablename__ = "stock_prices"
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    date = Column(DateTime)
    close_price = Column(Float)
    
    stock = relationship("Stock", back_populates="price_history")

class NewsEvent(Base):
    __tablename__ = "news_events"
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    title = Column(String)
    source = Column(String)
    published_at = Column(DateTime)
    sentiment_score = Column(Float)
    sentiment_label = Column(String)
    event_type = Column(String)
    
    stock = relationship("Stock", back_populates="news_events")

class AIInsight(Base):
    __tablename__ = "ai_insights"
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    generated_at = Column(DateTime)
    overall_sentiment_score = Column(Integer)
    risk_level = Column(String)
    recovery_potential = Column(String)
    insight_summary = Column(Text)
    future_scenario = Column(Text)
    
    stock = relationship("Stock", back_populates="ai_insights")

class Trade(Base):
    __tablename__ = "trades"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    action = Column(String)
    qty = Column(Integer)
    price_inr = Column(Float)
    total_value = Column(Float)
    timestamp = Column(DateTime)

class Portfolio(Base):
    __tablename__ = "portfolio"
    id = Column(Integer, primary_key=True, index=True)
    balance_inr = Column(Float, default=50000.0)
    updated_at = Column(DateTime)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock News Impact Analyzer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScenarioRequest(BaseModel):
    scenario: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/simulate")
def simulate_scenario(req: ScenarioRequest, db: Session = Depends(get_db)):
    stocks = db.query(Stock).all()
    results = []
    
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500, 
            detail="Gemini API Key missing! Please create a .env file and add GEMINI_API_KEY."
        )

    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Build prompt for Gemini
        prompt = f"You are an expert Indian stock market analyst. A user wants to know the impact of this hypothetical scenario:\n"
        prompt += f"SCENARIO: '{req.scenario}'\n\n"
        prompt += "Analyze how this exact scenario will affect each of the following specific Indian stocks based on their industry.\n"
        prompt += "Response must be exactly in valid JSON strictly following this array format without any markdown wrappers or ticks:\n"
        prompt += '''[
          {"symbol": "TCS", "score": 85, "impact": "Positive: IT companies will benefit from this..."},
          {"symbol": "RELIANCE", "score": 40, "impact": "Negative: Oil prices dropping..."}
        ]\n'''
        prompt += "Score ranges from 1 to 100 (where > 60 is positive, < 40 is negative).\n\n"
        prompt += "Stocks to analyze:\n"
        for s in stocks:
            prompt += f"- Symbol: {s.symbol}, Sector: {s.sector}\n"
            
        ai_resp = model.generate_content(prompt)
        raw_text = ai_resp.text
        
        # Clean potential markdown from response
        raw_text = raw_text.strip()
        if raw_text.startswith("```"):
            lines = raw_text.split('\n')
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_text = "\n".join(lines).strip()
            
        import json
        try:
            parsed_data = json.loads(raw_text)
        except json.JSONDecodeError:
            # Fallback if the AI messes up the format
            print("Warning: JSON decode error, string was:", raw_text)
            parsed_data = []
            for s in stocks:
               parsed_data.append({"symbol": s.symbol, "score": 50, "impact": "AI formatting error, try again."})
        
        for item in parsed_data:
            # Map back to our models
            s = next((stock for stock in stocks if stock.symbol == item.get("symbol", "")), None)
            if s:
                results.append({
                    "symbol": s.symbol,
                    "name": s.name,
                    "simulated_score": item.get("score", 50),
                    "impact_analysis": item.get("impact", "No data")
                })
        
        return results
    except Exception as e:
        print("Gemini API Error:", str(e))
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate simulation: {str(e)}")

def seed_real_data(db: Session):
    if db.query(Stock).count() >= 18:
        return # Already seeded

    print("Fetching LIVE Yahoo Finance Data...")
    db.query(AIInsight).delete()
    db.query(NewsEvent).delete()
    db.query(StockPrice).delete()
    db.query(Stock).delete()
    db.commit()
        
    stocks_data = [
        {"symbol": "RELIANCE", "yf_symbol": "RELIANCE.NS", "name": "Reliance Industries", "sector": "Conglomerate", "beh": "Stable giant, driven by retail and Jio telecom expansions. High correlation with Indian macro trends.", "cause": "Recent minor dip due to global oil price fluctuations impacting margins.", "rise": "Expected to rise as Jio's 5G monetization and retail expansion accelerate over the next quarter."},
        {"symbol": "TCS", "yf_symbol": "TCS.NS", "name": "Tata Consultancy Services", "sector": "IT", "beh": "Resilient IT bellwether. Moves largely based on US/EU tech spending and currency exchange rates.", "cause": "Fell slightly on fears of a slowdown in US tech spending and delayed project ramp-ups.", "rise": "Strong deal pipeline and AI integration services will boost margins and trigger a strong recovery."},
        {"symbol": "HDFCBANK", "yf_symbol": "HDFCBANK.NS", "name": "HDFC Bank", "sector": "Finance", "beh": "Heavyweight banking stock. Sensitive to RBI interest rates and domestic credit growth.", "cause": "Dropped due to concerns over credit-deposit ratio and squeezed net interest margins.", "rise": "As interest rate cuts materialize and deposit growth catches up, the stock is poised for a massive rebound."},
        {"symbol": "INFY", "yf_symbol": "INFY.NS", "name": "Infosys", "sector": "IT", "beh": "Highly liquid tech stock, sensitive to global outsourcing trends.", "cause": "Missed Q3 revenue guidance slightly due to macro uncertainties in US/EU.", "rise": "Cost optimization and winning mega-deals in generative AI will drive the stock up if conditions improve."},
        {"symbol": "ITC", "yf_symbol": "ITC.NS", "name": "ITC Ltd", "sector": "FMCG", "beh": "Defensive dividend stock. Reacts to government taxation on tobacco and FMCG volume growth.", "cause": "Fell due to speculation on increased taxation in the upcoming union budget.", "rise": "Strong Agri and FMCG margins will offset tobacco tax fears, making it a safe haven investment."},
        {"symbol": "TATAMOTORS", "yf_symbol": "TATAMOTORS.NS", "name": "Tata Motors", "sector": "Auto", "beh": "Stable long term growth with EV expansion in emerging markets and JLR performance.", "cause": "Negative sentiment due to global slowdown fears and temporary supply chain snags.", "rise": "Demand for new EV launches and strong JLR profitability will lead to a rapid recovery."},
        {"symbol": "SBI", "yf_symbol": "SBIN.NS", "name": "State Bank of India", "sector": "Finance", "beh": "Proxy for India's economy. Buoyed by infrastructure spending and corporate loan growth.", "cause": "Slight correction following profit booking after a massive rally in PSU stocks.", "rise": "Improving asset quality and government capex will drive the stock to new all-time highs."},
        {"symbol": "BHARTIARTL", "yf_symbol": "BHARTIARTL.NS", "name": "Bharti Airtel", "sector": "Telecom", "beh": "Oligopoly player. Very responsive to ARPU (Average Revenue Per User) hikes.", "cause": "Temporary dip due to capital expenditure concerns for rural 5G rollout.", "rise": "Tariff hikes and strong subscriber additions will boost free cash flows and stock price."},
        {"symbol": "ZOMATO", "yf_symbol": "ZOMATO.NS", "name": "Zomato", "sector": "Tech/Food", "beh": "High growth consumer tech. Very volatile based on profitability metrics.", "cause": "Dropped amid broader tech sell-off and concerns over Blinkit's expansion costs.", "rise": "Consistent profitability and scaling of quick commerce will drive aggressive growth if invested now."},
        {"symbol": "IRFC", "yf_symbol": "IRFC.NS", "name": "Indian Railway Finance", "sector": "Finance", "beh": "PSU stock driven by government railway infrastructure announcements.", "cause": "Fell due to market overvaluation concerns and retail profit booking.", "rise": "Massive government budget allocations for railway modernization make this a strong multi-year hold."},
        {"symbol": "SUZLON", "yf_symbol": "SUZLON.NS", "name": "Suzlon Energy", "sector": "Energy", "beh": "Renewable energy penny stock favorite. Driven by order book announcements.", "cause": "Corrected due to overall momentum cooling off in the mid-cap renewable sector.", "rise": "Debt reduction and continuous new order wins make it a strong candidate for explosive growth."},
        {"symbol": "PAYTM", "yf_symbol": "PAYTM.NS", "name": "One97 Communications", "sector": "Fintech", "beh": "Highly volatile, deeply impacted by regulatory actions from the RBI.", "cause": "Crashed due to severe RBI restrictions on its payments bank operations and licenses.", "rise": "If regulatory issues are resolved and merchant retention stays high, a steep dead-cat bounce or steady recovery is highly likely."},
        {"symbol": "HCLTECH", "yf_symbol": "HCLTECH.NS", "name": "HCL Technologies", "sector": "IT", "beh": "Consistent dividend payer among IT majors with strong infrastructure services.", "cause": "Fell inline with the broader IT index drop over margin compression warnings.", "rise": "Its strong mix of software products and services will yield steady upwards growth."},
        {"symbol": "MARUTI", "yf_symbol": "MARUTI.NS", "name": "Maruti Suzuki", "sector": "Auto", "beh": "Market leader in passenger vehicles. Sensitive to interest rates and rural demand.", "cause": "Slowdown in entry-level car sales and rising commodity prices affected sentiment.", "rise": "New SUV launches and rural recovery are expected to push the stock to fresh highs."},
        {"symbol": "ASIANPAINT", "yf_symbol": "ASIANPAINT.NS", "name": "Asian Paints", "sector": "Materials", "beh": "Normally a high-value steady compounding stock dependent on urban consumption and real estate.", "cause": "Price has gone low due to the Mid-Eastern crisis raising crude oil costs, compressing their raw material margins.", "rise": "Has immense potential to gain its normal value again soon enough as crude supply routes stabilize."},
        {"symbol": "INDIGO", "yf_symbol": "INDIGO.NS", "name": "InterGlobe Aviation", "sector": "Airline", "beh": "Highly valued market leader in Indian aviation, normally trades at a premium.", "cause": "Airspace restrictions and spiking Aviation Turbine Fuel (ATF) costs from the Mid-Eastern crisis have dragged the price down.", "rise": "Strong domestic travel demand ensures it will bounce right back to its normal value once geopolitical tensions ease."},
        {"symbol": "MRF", "yf_symbol": "MRF.NS", "name": "MRF Tyres", "sector": "Auto", "beh": "Ultra high-value stock known for massive pricing power and brand dominance.", "cause": "Raw material costs (synthetic rubber tied to crude oil) spiked due to the Mid-Eastern crisis, shrinking profit margins temporarily.", "rise": "Due to its undisputed pricing power, it is primed to pass costs and regain its normal ultra-high value very soon."},
        {"symbol": "BPCL", "yf_symbol": "BPCL.NS", "name": "Bharat Petroleum", "sector": "Energy", "beh": "Solid Oil Marketing Company (OMC) that normally maintains a stable valuation.", "cause": "Dropped because the Mid-Eastern crisis created volatility in refining margins and procurement hurdles.", "rise": "It has the structural solid foundation to recover to its normal value soon enough once global supply normalizes."},
    ]
    
    now = datetime.now()
    
    for s_data in stocks_data:
        try:
            print(f"Loading data for {s_data['symbol']}...")
            ticker = yf.Ticker(s_data["yf_symbol"])
            hist = ticker.history(period="3mo")
            
            if hist.empty:
                print(f"Warning: No historical data for {s_data['symbol']}")
                continue
                
            curr_price = float(hist['Close'].iloc[-1])
            market_cap = float(ticker.info.get("marketCap", random.uniform(50000.0, 1500000.0)))
            
            stock = Stock(
                symbol=s_data["symbol"], 
                name=s_data["name"], 
                sector=s_data["sector"],
                country="India",
                market_cap=market_cap, 
                current_price=curr_price,
                historical_behavior=s_data["beh"]
            )
            db.add(stock)
            db.commit()
            db.refresh(stock)
            
            # Add REAL historical prices
            for idx, row in hist.iterrows():
                dt = row.name.to_pydatetime() # Timestamp to pandas
                close_px = float(row['Close'])
                db.add(StockPrice(stock_id=stock.id, date=dt, close_price=round(close_px, 2)))
                
            # Add REAL news (or fallback to simulated if yf.news is empty)
            real_news = ticker.news
            if real_news:
                for n in real_news[:4]:
                    ts = n.get('providerPublishTime')
                    pub_date = datetime.fromtimestamp(ts) if ts else now - timedelta(days=random.randint(1, 10))
                    score = random.uniform(-1, 1) # Auto mock sentiment score
                    label = "POSITIVE" if score > 0.3 else "NEGATIVE" if score < -0.3 else "NEUTRAL"
                    
                    db.add(NewsEvent(
                        stock_id=stock.id, title=n.get('title', 'Market Update'),
                        source=n.get('publisher', 'Yahoo Finance'),
                        published_at=pub_date,
                        sentiment_score=score, sentiment_label=label, 
                        event_type="Real Market News"
                    ))
            else:
                event_types = ["earnings", "government policy", "foreign investment", "interest rate changes", "company announcement"]
                for _ in range(4):
                    score = random.uniform(-1, 1)
                    label = "POSITIVE" if score > 0.3 else "NEGATIVE" if score < -0.3 else "NEUTRAL"
                    db.add(NewsEvent(
                        stock_id=stock.id, title=f"Update: {random.choice(event_types).title()} impacts {stock.name}",
                        source=random.choice(["Moneycontrol", "Economic Times"]),
                        published_at=now - timedelta(days=random.randint(1, 85)),
                        sentiment_score=score, sentiment_label=label, event_type=random.choice(event_types)
                    ))
                
            # Maintain AI Insignt Baseline for specific UI reasons
            score_100 = random.randint(10, 95)
            risk = "High" if score_100 < 40 else "Medium" if score_100 < 70 else "Low"
            recovery = "High" if score_100 > 60 else "Medium" if score_100 > 30 else "Low"
            summary = f"Why it moved (Cause for fall/rise): {s_data['cause']} Overall AI Sentiment is {score_100}/100."
            scenario = f"If you invest now: {s_data['rise']}"
            
            db.add(AIInsight(
                stock_id=stock.id, generated_at=now, overall_sentiment_score=score_100,
                risk_level=risk, recovery_potential=recovery, insight_summary=summary, future_scenario=scenario
            ))
            db.commit()
            
        except Exception as e:
            print(f"Error seeding {s_data['symbol']}: {e}")
            db.rollback()

@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    seed_real_data(db)
    db.close()

@app.get("/api/stocks")
def list_stocks(min_price: Optional[float] = None, max_price: Optional[float] = None, db: Session = Depends(get_db)):
    query = db.query(Stock)
    if min_price is not None:
         query = query.filter(Stock.current_price >= min_price)
    if max_price is not None:
         query = query.filter(Stock.current_price <= max_price)
         
    stocks = query.all()
    result = []
    for s in stocks:
        insight = db.query(AIInsight).filter(AIInsight.stock_id == s.id).order_by(AIInsight.generated_at.desc()).first()
        score = insight.overall_sentiment_score if insight else 50
        
        prices = db.query(StockPrice).filter(StockPrice.stock_id == s.id).order_by(StockPrice.date.asc()).all()
        change = 0
        if len(prices) > 0:
             old = prices[0].close_price
             curr = prices[-1].close_price
             change = ((curr - old) / old) * 100

        result.append({
            "id": s.id, "symbol": s.symbol, "name": s.name,
            "current_price": round(s.current_price, 2), "sector": s.sector,
            "three_month_change": round(change, 2), "sentiment_score": score
        })
    return result

@app.get("/api/stocks/{id}")
def get_stock(id: int, db: Session = Depends(get_db)):
    stock = db.query(Stock).filter(Stock.id == id).first()
    if not stock: raise HTTPException(status_code=404)
        
    prices = db.query(StockPrice).filter(StockPrice.stock_id == id).order_by(StockPrice.date.asc()).all()
    news = db.query(NewsEvent).filter(NewsEvent.stock_id == id).order_by(NewsEvent.published_at.desc()).all()
    insights = db.query(AIInsight).filter(AIInsight.stock_id == id).order_by(AIInsight.generated_at.desc()).all()
    
    return {
        "id": stock.id, "symbol": stock.symbol, "name": stock.name,
        "sector": stock.sector, "current_price": round(stock.current_price, 2),
        "historical_behavior": stock.historical_behavior,
        "price_history": [{"date": p.date.isoformat(), "close_price": p.close_price} for p in prices],
        "news_events": [{"title": n.title, "source": n.source, "published_at": n.published_at.isoformat(), 
                         "sentiment_label": n.sentiment_label, "sentiment_score": n.sentiment_score, "event_type": n.event_type} for n in news],
        "ai_insights": [{"overall_sentiment_score": i.overall_sentiment_score, "risk_level": i.risk_level, 
                         "recovery_potential": i.recovery_potential, "insight_summary": i.insight_summary, 
                         "future_scenario": i.future_scenario} for i in insights]
    }

class TradeRequest(BaseModel):
    symbol: str
    action: str
    qty: int
    price_inr: float

@app.get("/api/portfolio")
def get_portfolio(db: Session = Depends(get_db)):
    portfolio = db.query(Portfolio).first()
    if not portfolio:
        portfolio = Portfolio(balance_inr=50000.0)
        db.add(portfolio)
        db.commit()
    
    trades = db.query(Trade).order_by(Trade.timestamp.desc()).all()
    
    holdings = {}
    for t in trades:
        if t.action == "BUY":
            holdings[t.symbol] = holdings.get(t.symbol, 0) + t.qty
        elif t.action == "SELL":
            holdings[t.symbol] = holdings.get(t.symbol, 0) - t.qty
            
    holdings = {k: v for k, v in holdings.items() if v > 0}
            
    return {
        "balance_inr": portfolio.balance_inr,
        "holdings": holdings,
        "recent_trades": [{"symbol": t.symbol, "action": t.action, "qty": t.qty, "price_inr": t.price_inr, "timestamp": t.timestamp.isoformat()} for t in trades[:10]]
    }

@app.post("/api/portfolio/trade")
def execute_trade(req: TradeRequest, db: Session = Depends(get_db)):
    portfolio = db.query(Portfolio).first()
    if not portfolio:
        portfolio = Portfolio(balance_inr=50000.0)
        db.add(portfolio)
        db.commit()
        
    total_value = req.qty * req.price_inr
    
    if req.action == "BUY" and portfolio.balance_inr < total_value:
        raise HTTPException(status_code=400, detail="Insufficient Balance")
        
    if req.action == "BUY":
        portfolio.balance_inr -= total_value
    else:
        portfolio.balance_inr += total_value
        
    portfolio.updated_at = datetime.now()
    trade = Trade(
        symbol=req.symbol, action=req.action,
        qty=req.qty, price_inr=req.price_inr,
        total_value=total_value, timestamp=datetime.now()
    )
    db.add(trade)
    db.commit()
    return {"status": "success", "balance": portfolio.balance_inr}
