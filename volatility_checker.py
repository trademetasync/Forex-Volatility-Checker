import requests
import pandas as pd
import os
from datetime import datetime, timedelta
from colorama import init, Fore, Style

# Initialize colorama
init()


# Configuration
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "your-rapid-api-key")
RAPIDAPI_HOST = "metasyc.p.rapidapi.com"
SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "NZDUSD", "EURJPY", "GBPJPY"]
TIMEFRAME = "M15"  # 15-minute candles
HOURS_BACK = 24




def fetch_ohlc(symbol: str):
    url = f"https://{RAPIDAPI_HOST}/ohlc"
    headers = {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": RAPIDAPI_HOST
    }
    
    # Calculate date range
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=HOURS_BACK)
    
    params = {
        "symbol": symbol,
        "timeframe": TIMEFRAME,
        "date_from": start_time.strftime("%Y-%m-%d %H:%M:%S"),
        "date_to": end_time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            return pd.DataFrame(response.json())
        else:
            print(f"❌ Error fetching {symbol}: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Request failed for {symbol}: {e}")
        return None
    

def calculate_pip_range(df: pd.DataFrame, symbol: str) -> float:
    if df.empty or 'high' not in df.columns or 'low' not in df.columns:
        return 0.0
    
    # Determine pip size
    if 'JPY' in symbol:
        pip_multiplier = 100   # JPY pairs: 0.01 = 1 pip
    else:
        pip_multiplier = 10000 # Most pairs: 0.0001 = 1 pip
    
    # Calculate average pip range per candle
    avg_range_pips = ((df['high'] - df['low']) * pip_multiplier).mean()
    return round(avg_range_pips, 1)


def display_results(volatility_data: list):
    print("\n" + "="*60)
    print(f"{Fore.CYAN + Style.BRIGHT}⚡ FOREX VOLATILITY CHECKER{Style.RESET_ALL}")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"📊 Last {HOURS_BACK} hours | Timeframe: {TIMEFRAME}")
    print("="*60)
    
    for i, (symbol, pips) in enumerate(volatility_data, 1):
        if pips > 100:
            color = Fore.RED
        elif pips > 50:
            color = Fore.YELLOW
        else:
            color = Fore.GREEN
        
        print(f"{i:2}. {symbol:<8} {color}{pips:>6.1f} pips{Style.RESET_ALL}")
    
    print("="*60)
    print(f"{Fore.WHITE}💡 Tips:{Style.RESET_ALL}")
    print(f"  🔺 High volatility: Great for trend followers")
    print(f"  🔻 Low volatility: Watch for breakouts or avoid")
    print(f"  ⚠️  Always adjust stop-loss to current volatility")
    print("="*60)


    
def main():
    print("🤖 Starting Volatility Checker...")
    
    if RAPIDAPI_KEY == "your_api_key_here":
        print(f"{Fore.RED}❌ Please set your RAPIDAPI_KEY in environment variables{Style.RESET_ALL}")
        return
    
    volatility_data = []
    
    for symbol in SYMBOLS:
        print(f"📊 Fetching data for {symbol}...")
        df = fetch_ohlc(symbol)
        if df is not None and not df.empty:
            avg_pips = calculate_pip_range(df, symbol)
            volatility_data.append((symbol, avg_pips))
        else:
            volatility_data.append((symbol, 0.0))
    
    # Sort by volatility
    volatility_data.sort(key=lambda x: x[1], reverse=True)
    
    # Show results
    display_results(volatility_data)

if __name__ == "__main__":
    main()
