from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from django.conf import settings

@login_required
def planner_dashboard(request):
    return render(request, 'tools/planner_dashboard.html')

@login_required
def planner_personal(request):
    return render(request, 'tools/planner_personal.html')

@login_required
def planner_prop_firms(request):
    return render(request, 'tools/planner_propfirms.html')

@login_required
def planner_withdrawal(request):
    return render(request, 'tools/planner_withdrawal.html')

@login_required
def planner_finance(request):
    return render(request, 'tools/planner_finance.html')
import requests

@login_required
def market_analysis(request):
    # --- 1. Alpha Vantage Feed (Detailed Forex Quote) ---
    av_market_data = None
    av_error = None
    try:
        from alpha_vantage.foreignexchange import ForeignExchange
        fx = ForeignExchange(key=settings.ALPHA_VANTAGE_API_KEY)
        data, _ = fx.get_currency_exchange_rate("EUR", "USD")
        av_market_data = {
            'rate': data.get('5. Exchange Rate'),
            'pair': 'EUR/USD',
            'refresh': data.get('6. Last Refreshed'),
            'timezone': data.get('7. Time Zone'),
            'bid': data.get('8. Bid Price'),
            'ask': data.get('9. Ask Price'),
        }
    except Exception as e:
        av_error = "API Rate Limit or Disconnect."

    # --- 2. Twelve Data Feed (Multi-Asset Global Pricing) ---
    td_market_data = []
    td_error = None
    try:
        url = f"https://api.twelvedata.com/price?symbol=BTC/USD,AAPL,SPX&apikey={settings.TWELVEDATA_API_KEY}"
        response = requests.get(url, timeout=5)
        raw_data = response.json()
        
        if "status" in raw_data and raw_data["status"] == "error":
            td_error = raw_data.get("message", "Twelve Data API Error")
        else:
            for symbol, details in raw_data.items():
                if isinstance(details, dict) and "price" in details:
                    price_val = float(details['price'])
                    # Format standard stocks nicely, but allow btc to retain decimals
                    f_price = f"{price_val:,.2f}" if price_val > 10 else f"{price_val}"
                    td_market_data.append({
                        'symbol': symbol,
                        'price': f_price
                    })
    except Exception as e:
        td_error = "Connection dropped. Twelve Data feed offline."

    context = {
        'av_market_data': av_market_data,
        'av_error': av_error,
        'td_market_data': td_market_data,
        'td_error': td_error,
    }
    return render(request, 'tools/market.html', context)
