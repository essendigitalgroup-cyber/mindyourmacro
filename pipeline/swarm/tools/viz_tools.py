import os
import logging
import yfinance as yf
import plotly.graph_objects as go
from great_tables import GT, md, html
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GreatTablesBuilder:
    def build_fee_table(self, data):
        """
        Builds a Fee Comparison Table using Great Tables.
        Data: List of dicts [{'Company': 'Augusta', 'Fees': '$50', ...}]
        Returns: HTML string (ready for embedding).
        """
        try:
            df = pd.DataFrame(data)
            
            # Basic table
            gt = (
                GT(df)
                .tab_header(
                    title="Fee Comparison & Costs",
                    subtitle="Verified 2026 Fee Schedules"
                )
                .fmt_currency(columns=["Setup Fee", "Annual Fees"], currency="USD")
                .tab_options(
                    table_font_names="Inter",
                    data_row_padding="12px"
                )
            )
            
            return gt.as_raw_html()
        except Exception as e:
            logger.error(f"Great Table build failed: {e}")
            return "<!-- Table Error -->"

class PlotlyBuilder:
    def build_price_chart(self, ticker="GC=F", period="5y", title="Gold Price History"):
        """
        Builds a Plotly Line Chart for the ticker.
        Saves to site/assets/charts/ and returns paths.
        """
        try:
            # Fetch Data
            df = yf.download(ticker, period=period, progress=False)
            if df.empty:
                logger.error(f"No data for {ticker}")
                return None
                
            # Build Chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name=title))
            
            fig.update_layout(
                title=title,
                xaxis_title="Year",
                yaxis_title="Price (USD)",
                template="plotly_white",
                hovermode="x unified"
            )
            
            # Ensure dir
            charts_dir = os.path.join(os.getcwd(), "site", "assets", "charts")
            if not os.path.exists(charts_dir):
                os.makedirs(charts_dir)
                
            filename = f"{ticker}_{period}.html"
            filepath = os.path.join(charts_dir, filename)
            
            # Save HTML (Partial, div only)
            fig.write_html(filepath, full_html=False, include_plotlyjs='cdn')
            
            return f"/assets/charts/{filename}"
            
        except Exception as e:
            logger.error(f"Plotly build failed: {e}")
            return None

if __name__ == "__main__":
    # Test
    viz = PlotlyBuilder()
    path = viz.build_price_chart()
    print(f"Chart saved to: {path}")
    
    gt = GreatTablesBuilder()
    html_out = gt.build_fee_table([
        {"Company": "Augusta", "Setup Fee": 50, "Annual Fees": 100},
        {"Company": "Goldco", "Setup Fee": 0, "Annual Fees": 125}
    ])
    print("Table generated.")
