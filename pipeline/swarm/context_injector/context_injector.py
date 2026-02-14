
import os
import json
import logging
import requests
from datetime import datetime
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
import yfinance as yf
from tavily import TavilyClient

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - ContextInjector - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
MARKET_CONTEXT_FILE = os.path.join(SHARED_DIR, "market_context.txt")

class ContextInjector:
    def __init__(self):
        self.agent = SwarmAgent("ContextInjector")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None
            logger.warning("No TAVILY_API_KEY found.")
        
        self.fred_key = os.getenv("FRED_API_KEY")

    def fetch_yfinance_data(self):
        """Fetches institutional data via yfinance (Free/Accurate)."""
        data = {}
        tickers = {
            "Gold Spot": "GC=F",
            "10-Year Yield": "^TNX",
            "DXY": "DX-Y.NYB",
            "S&P 500": "^GSPC"
        }
        
        for name, ticker in tickers.items():
            try:
                t = yf.Ticker(ticker)
                # Get the latest price (most recent close or live price)
                hist = t.history(period="1d")
                if not hist.empty:
                    val = hist['Close'].iloc[-1]
                    # Format nicely
                    if name == "10-Year Yield":
                        data[name] = f"{val:.2f}%"
                    elif name in ["Gold Spot", "S&P 500"]:
                        data[name] = f"${val:,.2f}"
                    else:
                        data[name] = f"{val:.2f}"
            except Exception as e:
                logger.error(f"yfinance failed for {name}: {e}")
        
        return data

    def fetch_fred_data(self):
        """Fetches institutional macro data from FRED (Federal Reserve)."""
        if not self.fred_key:
            return {}
        
        data = {}
        series = {
            "Latest CPI": "CPIAUCSL",
            "M2 Money Supply": "M2SL"
        }
        
        for name, series_id in series.items():
            try:
                url = f"https://api.stlouisfed.org/fred/series/observations?series_id={series_id}&api_key={self.fred_key}&file_type=json&sort_order=desc&limit=1"
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    obs = resp.json().get("observations", [])
                    if obs:
                        val = float(obs[0]['value'])
                        if name == "Latest CPI":
                            # For CPI, we typically want the YoY change, but for now we'll just get the index
                            # Actually, let's just get the raw value and let Orion handle the comparison if needed.
                            # Better: Get the last 13 months to calculate YoY in the script.
                            yoy_url = f"https://api.stlouisfed.org/fred/series/observations?series_id={series_id}&api_key={self.fred_key}&file_type=json&sort_order=desc&limit=13"
                            yoy_resp = requests.get(yoy_url, timeout=10)
                            if yoy_resp.status_code == 200:
                                yobs = yoy_resp.json().get("observations", [])
                                if len(yobs) >= 13:
                                    current = float(yobs[0]['value'])
                                    prev_year = float(yobs[12]['value'])
                                    yoy = ((current - prev_year) / prev_year) * 100
                                    data[name] = f"{yoy:.1f}% (YoY)"
                        else:
                            data[name] = f"${val:,.1f}B" if name == "M2 Money Supply" else str(val)
                logger.info(f"FRED data for {name}: {data.get(name)}")
            except Exception as e:
                logger.error(f"FRED failed for {name}: {e}")
        
        return data

    def fetch_coingecko_data(self):
        """Fetches BTC and ETH prices from CoinGecko (Free, no key)."""
        data = {}
        try:
            url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd&include_24hr_change=true"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                prices = resp.json()
                if "bitcoin" in prices:
                    btc = prices["bitcoin"]
                    data["Bitcoin (BTC)"] = f"${btc['usd']:,.2f} ({btc.get('usd_24h_change', 0):+.1f}%)"
                if "ethereum" in prices:
                    eth = prices["ethereum"]
                    data["Ethereum (ETH)"] = f"${eth['usd']:,.2f} ({eth.get('usd_24h_change', 0):+.1f}%)"
                logger.info(f"CoinGecko data: {data}")
            else:
                logger.warning(f"CoinGecko returned {resp.status_code}")
        except Exception as e:
            logger.error(f"CoinGecko fetch failed: {e}")
        return data

    def fetch_market_data(self):
        """Fetches live market data points using yfinance first, then Tavily."""
        # 1. Start with Institutional Data
        logger.info("Fetching yfinance data...")
        data = self.fetch_yfinance_data()
        
        # 1b. Add crypto from CoinGecko
        logger.info("Fetching CoinGecko data...")
        crypto = self.fetch_coingecko_data()
        data.update(crypto)
        
        # 1c. Add macro from FRED
        logger.info("Fetching FRED institutional data...")
        fred = self.fetch_fred_data()
        data.update(fred)
        
        # 2. Check for missing gaps (especially CPI)
        missing = []
        if "Latest CPI" not in data:
            missing.append("US CPI inflation rate latest")
        
        # If we have some data but need more, or have nothing
        if missing and self.tavily:
            logger.info(f"Fetching missing data via Tavily: {missing}")
            for q in missing:
                try:
                    results = self.tavily.search(query=q, search_depth="basic", max_results=2)
                    content = "\n".join([r['content'] for r in results.get('results', [])])
                    # Add to a 'raw' block for the LLM to process later
                    data["TAVILY_RAW"] = data.get("TAVILY_RAW", "") + f"\nQUERY: {q}\n{content}\n"
                except Exception as e:
                    logger.error(f"Tavily fallback failed: {e}")

        return data

    def synthesize_context(self, data):
        """Synthesizes structured and raw data into a clean context block."""
        date_str = datetime.now().strftime("%B %d, %Y")
        
        # Prepare the base data string
        base_data = "\n".join([f"{k}: {v}" for k, v in data.items() if k != "TAVILY_RAW"])
        raw_tavily = data.get("TAVILY_RAW", "No additional raw data.")

        prompt = f"""
        You are a Market Data Analyst.
        
        TASK: Combine the STRUCTURED data and RAW search results below into a tight summary block.
        
        STRUCTURED DATA (High Precision):
        {base_data}
        
        RAW SEARCH DATA (Needs extraction):
        {raw_tavily}
        
        OUTPUT FORMAT (Strictly follow this):
        
        CURRENT MARKET DATA (as of {date_str}):
        - Gold Spot: [Value from structured if present, else raw]
        - 10-Year Yield: [Value from structured if present, else raw]
        - DXY (Dollar Index): [Value from structured if present, else raw]
        - Latest CPI: [Value from FRED or raw search results]
        - M2 Money Supply: [Value from FRED if present]
        - S&P 500: [Value from structured if present, else raw]
        - Bitcoin (BTC): [Value from structured if present]
        - Ethereum (ETH): [Value from structured if present]
        
        INSTRUCTIONS:
        1. Prioritize STRUCTURED DATA over RAW SEARCH DATA.
        2. Format all numbers cleanly (e.g. $X,XXX.XX or X.XX%).
        3. Do not add commentary. Just the data block.
        """
        
        try:
            return self.agent.think(prompt, system_message="You are a Market Data Analyst. Output only the data block.")
        except Exception as e:
            logger.error(f"Failed to synthesize context: {e}")
            return None

    def run(self):
        logger.info("Fetching live market data...")
        raw_data = self.fetch_market_data()
        
        if not raw_data:
            logger.error("No market data fetched.")
            return

        logger.info("Synthesizing market context...")
        context = self.synthesize_context(raw_data)
        
        if context:
            with open(MARKET_CONTEXT_FILE, "w") as f:
                f.write(context)
            logger.info(f"Market context saved to {MARKET_CONTEXT_FILE}")
            logger.info(f"\n{context}")
        else:
            logger.error("Failed to generate market context.")

if __name__ == "__main__":
    injector = ContextInjector()
    injector.run()
