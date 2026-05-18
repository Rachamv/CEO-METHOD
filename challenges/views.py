from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import ChallengeTier, TradingAccount, Trade
from django.conf import settings
from django.utils import timezone
import requests
import decimal
from django.http import JsonResponse
from django.core.cache import cache

def get_contract_size(symbol):
    if symbol in ['XAU/USD']: return 100
    if symbol in ['XAG/USD']: return 5000
    if symbol in ['BTC/USD', 'ETH/USD', 'SOL/USD']: return 1
    return 100000 # default

def calculate_pnl(symbol, diff, lot_size, current_price):
    contract_size = decimal.Decimal(str(get_contract_size(symbol)))
    if symbol in ['USD/JPY', 'USD/CAD', 'USD/CHF']:
        return (diff * contract_size * lot_size) / decimal.Decimal(str(current_price))
    else:
        return diff * contract_size * lot_size

def fetch_live_prices(symbols):
    if not symbols: return {}
    
    # Sort symbols so the cache key is consistent regardless of order
    sorted_symbols = sorted(symbols)
    symbol_str = ",".join(sorted_symbols)
    cache_key = f"twelvedata_prices_{symbol_str}"
    
    cached_prices = cache.get(cache_key)
    if cached_prices:
        return {sym: decimal.Decimal(str(price)) for sym, price in cached_prices.items()}
        
    url = f"https://api.twelvedata.com/price?symbol={symbol_str}&apikey={settings.TWELVEDATA_API_KEY}"
    try:
        resp = requests.get(url, timeout=5).json()
        prices = {}
        if len(sorted_symbols) == 1:
            if 'price' in resp:
                prices[sorted_symbols[0]] = decimal.Decimal(resp['price'])
        else:
            for sym in sorted_symbols:
                if sym in resp and 'price' in resp[sym]:
                    prices[sym] = decimal.Decimal(resp[sym]['price'])
                    
        if prices:
            # Store in cache for 15 seconds
            cache.set(cache_key, prices, 15)
            
        return prices
    except Exception:
        return {}

def evaluate_account_equity(account, current_symbol):
    active_trades = account.trades.filter(is_open=True)
    symbols_to_fetch = set([t.symbol for t in active_trades])
    if current_symbol:
        symbols_to_fetch.add(current_symbol)
    
    prices = fetch_live_prices(list(symbols_to_fetch))
    
    total_floating_pnl = decimal.Decimal('0.00')
    
    for trade in active_trades:
        trade_price = prices.get(trade.symbol)
        if not trade_price:
            continue
            
        should_close = False
        if trade.trade_type == 'BUY':
            if trade.stop_loss and trade_price <= trade.stop_loss: should_close = True
            elif trade.take_profit and trade_price >= trade.take_profit: should_close = True
        elif trade.trade_type == 'SELL':
            if trade.stop_loss and trade_price >= trade.stop_loss: should_close = True
            elif trade.take_profit and trade_price <= trade.take_profit: should_close = True
            
        diff = trade_price - trade.entry_price
        if trade.trade_type == 'SELL':
            diff = -diff
            
        pl = calculate_pnl(trade.symbol, diff, trade.lot_size, trade_price)
        
        if should_close:
            trade.exit_price = trade_price
            trade.profit_loss = pl
            trade.is_open = False
            trade.closed_at = timezone.now()
            trade.save()
            
            account.current_balance += pl
            if account.current_balance > account.high_water_mark:
                account.high_water_mark = account.current_balance
        else:
            total_floating_pnl += pl
            trade.current_pnl = pl
            
    live_equity = account.current_balance + total_floating_pnl
    
    if account.status not in ['Passed', 'Failed']:
        if live_equity <= account.hard_breach_limit or live_equity <= account.daily_breach_limit:
            account.status = 'Failed'
        elif live_equity >= account.target_balance:
            account.status = 'Passed'
    account.save()
            
    return prices, total_floating_pnl, live_equity

def challenge_list(request):
    tiers = ChallengeTier.objects.all().order_by('account_size')
    return render(request, 'challenges/list.html', {'tiers': tiers})

@login_required
def challenge_checkout(request, tier_id):
    tier = ChallengeTier.objects.get(id=tier_id)
    pay_later = request.GET.get('pay_later') == 'true'
    
    context = {
        'tier': tier,
        'pay_later': pay_later,
        'final_price': tier.price * 2 if pay_later else tier.price
    }
    return render(request, 'challenges/checkout.html', context)

@login_required
def mock_payment_process(request, tier_id):
    if request.method == "POST":
        tier = get_object_or_404(ChallengeTier, id=tier_id)
        
        # In a real app, verify Stripe payment here.
        # Since this is mock, we just create the account immediately.
        
        account = TradingAccount.objects.create(
            user=request.user,
            tier=tier,
            status='Phase 1' if tier.challenge_type == '2-Phase' else 'Active',
            starting_balance=tier.account_size,
            current_balance=tier.account_size,
            high_water_mark=tier.account_size,
            start_of_day_balance=tier.account_size
        )
        
        from django.contrib import messages
        messages.success(request, f"Payment successful! Your {tier.name} account has been provisioned.")
        
        return redirect('home')
        
    return redirect('challenge_checkout', tier_id=tier_id)

@login_required
def challenge_analytics(request, account_id):
    account = get_object_or_404(TradingAccount, id=account_id, user=request.user)
    
    trades = account.trades.filter(is_open=False)
    total_trades = trades.count()
    
    winning_trades = trades.filter(profit_loss__gt=0)
    losing_trades = trades.filter(profit_loss__lt=0) # Consider 0 as breakeven, not loss, but let's be simple
    
    total_wins = winning_trades.count()
    total_losses = losing_trades.count()
    
    win_rate = (total_wins / total_trades * 100) if total_trades > 0 else 0
    
    gross_profit = sum([t.profit_loss for t in winning_trades]) if total_wins else decimal.Decimal('0')
    gross_loss = sum([abs(t.profit_loss) for t in losing_trades]) if total_losses else decimal.Decimal('0')
    
    profit_factor = float(gross_profit / gross_loss) if gross_loss > 0 else (float(gross_profit) if gross_profit > 0 else 0)
    
    average_win = (gross_profit / total_wins) if total_wins > 0 else 0
    average_loss = (gross_loss / total_losses) if total_losses > 0 else 0
    
    # Long vs Short
    long_trades = trades.filter(trade_type='BUY')
    short_trades = trades.filter(trade_type='SELL')
    
    long_count = long_trades.count()
    short_count = short_trades.count()
    
    long_wins = long_trades.filter(profit_loss__gt=0).count()
    short_wins = short_trades.filter(profit_loss__gt=0).count()
    
    long_win_pct = (long_wins / long_count * 100) if long_count > 0 else 0
    short_win_pct = (short_wins / short_count * 100) if short_count > 0 else 0
    
    # Trading Days
    from django.db.models.functions import TruncDate
    trading_days = trades.annotate(date=TruncDate('closed_at')).values('date').distinct().count()
    
    # Equity curve
    equity_curve = [float(account.starting_balance)]
    current_eq = account.starting_balance
    for t in trades.order_by('closed_at'):
        current_eq += t.profit_loss
        equity_curve.append(float(current_eq))
        
    if len(equity_curve) < 2:
        equity_curve = [float(account.starting_balance), float(account.current_balance)]
        
    context = {
        'account': account,
        'total_trades': total_trades,
        'win_rate': round(win_rate, 1),
        'profit_factor': round(profit_factor, 2),
        'average_win': round(average_win, 2),
        'average_loss': round(average_loss, 2),
        'total_wins': total_wins,
        'total_losses': total_losses,
        'trading_days': trading_days,
        'long_count': long_count,
        'long_win_pct': round(long_win_pct, 1),
        'short_count': short_count,
        'short_win_pct': round(short_win_pct, 1),
        'equity_curve': equity_curve,
        'equity_labels': [f"Trade {i}" for i in range(len(equity_curve))]
    }
    
    return render(request, 'challenges/analytics.html', context)

@login_required
def trading_terminal(request, account_id):
    account = get_object_or_404(TradingAccount, id=account_id, user=request.user)
    symbol = request.GET.get('symbol', 'EUR/USD')
    
    # 1. Evaluate open trades, check SL/TP, and fetch live prices for all active symbols
    prices, total_floating_pnl, live_equity = evaluate_account_equity(account, symbol)
    
    live_price_data = None
    td_error = None
    if symbol in prices:
        live_price_data = {'price': str(prices[symbol])}
    else:
        td_error = "Feed disconnected or unavailable"
        
    # Temporary attribute to show live equity on the frontend without saving it to DB
    account.current_balance = live_equity 
    
    # 2. Fetch technical indicators (Alpha Vantage)
    rsi_val = None
    sma_val = None
    av_error = None

    active_trades = account.trades.filter(is_open=True).order_by('-opened_at')
    trade_history = account.trades.filter(is_open=False).order_by('-closed_at')[:5]

    context = {
        'account': account,
        'symbol': symbol,
        'live_price': live_price_data,
        'td_error': td_error,
        'rsi': rsi_val,
        'sma': sma_val,
        'av_error': av_error,
        'active_trades': active_trades,
        'trade_history': trade_history
    }
    return render(request, 'challenges/terminal.html', context)

@login_required
def execute_trade(request, account_id):
    if request.method == "POST":
        account = get_object_or_404(TradingAccount, id=account_id, user=request.user)
        
        if account.status in ['Passed', 'Failed']:
            return redirect('trading_terminal', account_id=account_id)
            
        action = request.POST.get('action') # 'BUY', 'SELL', 'CLOSE'
        
        if action in ['BUY', 'SELL']:
            symbol = request.POST.get('symbol', 'EUR/USD')
            price = request.POST.get('price')
            lot_size = decimal.Decimal(request.POST.get('lot_size', 1.0))
            
            if price:
                sl = request.POST.get('stop_loss')
                tp = request.POST.get('take_profit')
                Trade.objects.create(
                    account=account,
                    symbol=symbol,
                    trade_type=action,
                    entry_price=decimal.Decimal(price),
                    lot_size=lot_size,
                    stop_loss=decimal.Decimal(sl) if sl else None,
                    take_profit=decimal.Decimal(tp) if tp else None
                )
        
        elif action == 'CLOSE':
            trade_id = request.POST.get('trade_id')
            close_price = decimal.Decimal(request.POST.get('close_price', 0))
            trade = Trade.objects.get(id=trade_id, account=account)
            
            if trade.is_open and close_price:
                diff = close_price - trade.entry_price
                if trade.trade_type == 'SELL':
                    diff = -diff
                
                pl = calculate_pnl(trade.symbol, diff, trade.lot_size, close_price)
                
                trade.exit_price = close_price
                trade.profit_loss = pl
                trade.is_open = False
                trade.closed_at = timezone.now()
                trade.save()
                
                # Deduct or Add to the user's simulation balance
                account.current_balance += pl
                if account.current_balance > account.high_water_mark:
                    account.high_water_mark = account.current_balance
                    
                # Evaluate challenge rules
                if account.current_balance <= account.hard_breach_limit:
                    account.status = 'Failed'
                elif account.current_balance <= account.daily_breach_limit:
                    account.status = 'Failed'
                elif account.current_balance >= account.target_balance:
                    account.status = 'Passed'
                    
                account.save()
                
    return redirect('trading_terminal', account_id=account_id)

@login_required
def terminal_updates(request, account_id):
    account = get_object_or_404(TradingAccount, id=account_id, user=request.user)
    symbol = request.GET.get('symbol', 'EUR/USD')
    
    prices, total_floating_pnl, live_equity = evaluate_account_equity(account, symbol)
    
    current_price = prices.get(symbol)

    active_trades = account.trades.filter(is_open=True).order_by('-opened_at')
    trades_data = []
    for t in active_trades:
        trades_data.append({
            'id': t.id,
            'symbol': t.symbol,
            'trade_type': t.trade_type,
            'entry_price': str(t.entry_price),
            'sl': str(t.stop_loss) if t.stop_loss else None,
            'tp': str(t.take_profit) if t.take_profit else None,
            'lot_size': str(t.lot_size),
            'floating_pnl': str(round(getattr(t, 'current_pnl', 0.00), 2)),
            'opened_at': t.opened_at.strftime("%H:%M:%S")
        })

    return JsonResponse({
        'price': str(current_price) if current_price else None,
        'equity': str(round(live_equity, 2)),
        'status': account.status,
        'active_trades': trades_data
    })
