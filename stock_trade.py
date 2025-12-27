# trading_bot.py - Complete quant finance project
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import plotly.graph_objects as go
from ta.trend import SMAIndicator, EMAIndicator
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
import warnings
warnings.filterwarnings('ignore')

class TradingBot:
    def __init__(self):
        self.symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS']  # Indian stocks
        self.data = {}
        self.signals = {}
        
    def fetch_data(self, period='6mo'):
        """Fetch real market data"""
        print("📈 Fetching live market data...")
        for symbol in self.symbols:
            self.data[symbol] = yf.download(symbol, period=period)
            print(f"Loaded {symbol}: {len(self.data[symbol])} candles [web:3]")
    
    def generate_technical_indicators(self):
        """Calculate professional trading indicators"""
        for symbol, df in self.data.items():
            # Moving averages
            df['SMA_20'] = SMAIndicator(df['Close'], window=20).sma_indicator()
            df['SMA_50'] = SMAIndicator(df['Close'], window=50).sma_indicator()
            df['EMA_12'] = EMAIndicator(df['Close'], window=12).ema_indicator()
            
            # RSI
            df['RSI'] = RSIIndicator(df['Close']).rsi()
            
            # Bollinger Bands
            bb = BollingerBands(df['Close'])
            df['BB_High'] = bb.bollinger_hband()
            df['BB_Low'] = bb.bollinger_lband()
            
            # Volume SMA
            df['Volume_SMA'] = df['Volume'].rolling(20).mean()
    
    def generate_signals(self):
        """Generate BUY/SELL signals using strategy"""
        for symbol, df in self.data.items():
            signals = []
            positions = []
            
            for i in range(1, len(df)):
                # Golden cross (bullish)
                if (df['SMA_20'].iloc[i] > df['SMA_50'].iloc[i] and 
                    df['SMA_20'].iloc[i-1] <= df['SMA_50'].iloc[i-1]):
                    signals.append('BUY')
                    positions.append(1)
                
                # Death cross (bearish)
                elif (df['SMA_20'].iloc[i] < df['SMA_50'].iloc[i] and 
                      df['SMA_20'].iloc[i-1] >= df['SMA_50'].iloc[i-1]):
                    signals.append('SELL')
                    positions.append(-1)
                
                # RSI oversold/overbought
                elif df['RSI'].iloc[i] < 30:
                    signals.append('BUY (RSI)')
                    positions.append(1)
                elif df['RSI'].iloc[i] > 70:
                    signals.append('SELL (RSI)')
                    positions.append(-1)
                else:
                    signals.append('-')
                    positions.append(0)
            
            df['Signal'] = ['-'] + signals
            df['Position'] = [0] + positions
            self.signals[symbol] = df
    
    def backtest_strategy(self):
        """Calculate strategy performance"""
        results = {}
        for symbol, df in self.signals.items():
            df['Returns'] = df['Close'].pct_change()
            df['Strategy_Returns'] = df['Returns'] * df['Position'].shift(1)
            
            total_return = df['Strategy_Returns'].sum() * 100
            buy_hold = df['Returns'].sum() * 100
            sharpe = df['Strategy_Returns'].mean() / df['Strategy_Returns'].std() * np.sqrt(252)
            
            results[symbol] = {
                'Strategy_Return': f"{total_return:.2f}%",
                'Buy_Hold': f"{buy_hold:.2f}%",
                'Sharpe_Ratio': f"{sharpe:.2f}",
                'Total_Signals': len(df[df['Position'] != 0])
            }
        
        return pd.DataFrame(results).T
    
    def create_trading_dashboard(self):
        """Generate interactive trading charts"""
        fig = go.Figure()
        
        for symbol, df in list(self.signals.items())[:2]:  # First 2 stocks
            fig.add_trace(go.Candlestick(
                x=df.index, open=df['Open'], high=df['High'],
                low=df['Low'], close=df['Close'], name=symbol
            ))
            
            # Buy signals
            buy_signals = df[df['Signal'] == 'BUY']
            fig.add_trace(go.Scatter(x=buy_signals.index, y=buy_signals['Low']*0.98,
                                   mode='markers', marker=dict(color='green', size=10),
                                   name=f'{symbol} BUY'))
            
            # Sell signals
            sell_signals = df[df['Signal'] == 'SELL']
            fig.add_trace(go.Scatter(x=sell_signals.index, y=sell_signals['High']*1.02,
                                   mode='markers', marker=dict(color='red', size=10),
                                   name=f'{symbol} SELL'))
        
        fig.update_layout(title="Algorithmic Trading Bot - Live Signals",
                         height=600, xaxis_rangeslider_visible=False)
        fig.write_html("trading_dashboard.html")
        print("Trading dashboard saved [web:3]")
    
    def run_complete_analysis(self):
        """Execute full trading pipeline"""
        print("💹 Starting Algorithmic Trading Bot...")
        self.fetch_data()
        self.generate_technical_indicators()
        self.generate_signals()
        results = self.backtest_strategy()
        print("\n📊 BACKTEST RESULTS:")
        print(results)
        self.create_trading_dashboard()
        results.to_csv('trading_results.csv')
        print("✅ Trading analysis complete! [web:3]")

# RUN PROJECT
if __name__ == "__main__":
    bot = TradingBot()
    bot.run_complete_analysis()
