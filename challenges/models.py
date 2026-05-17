from django.db import models
from django.contrib.auth.models import User

class ChallengeTier(models.Model):
    name = models.CharField(max_length=100, help_text="e.g., $100k Evaluation Phase 1")
    account_size = models.DecimalField(max_digits=12, decimal_places=2)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0.00, help_text="Upfront fee")
    challenge_type = models.CharField(max_length=50, default="2-Step", help_text="1-Step or 2-Step")
    
    # Core Metrics
    profit_target_pct = models.DecimalField(max_digits=5, decimal_places=2, help_text="Percentage to pass")
    max_drawdown_pct = models.DecimalField(max_digits=5, decimal_places=2, help_text="Max loss limit")
    daily_loss_pct = models.DecimalField(max_digits=5, decimal_places=2, help_text="Max daily limit")
    
    # Extras
    minimum_trading_days = models.IntegerField(default=5)
    performance_reward_pct = models.IntegerField(default=15, help_text="Reward from challenge phase")
    refund_eligible = models.BooleanField(default=True)
    allows_pay_later = models.BooleanField(default=True, help_text="Allows 2x price deduction from payout")
    
    def __str__(self):
        return f"{self.name} (${self.price})"

class TradingAccount(models.Model):
    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Phase 2', 'Phase 2'),
        ('Funded', 'Funded'),
        ('Passed', 'Passed'),
        ('Failed', 'Failed'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trading_accounts')
    tier = models.ForeignKey(ChallengeTier, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    
    # Financials
    starting_balance = models.DecimalField(max_digits=12, decimal_places=2)
    current_balance = models.DecimalField(max_digits=12, decimal_places=2)
    high_water_mark = models.DecimalField(max_digits=12, decimal_places=2)
    start_of_day_balance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    last_daily_reset = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def target_balance(self):
        return self.starting_balance * (1 + (self.tier.profit_target_pct / 100))
        
    @property
    def hard_breach_limit(self):
        return self.starting_balance * (1 - (self.tier.max_drawdown_pct / 100))
        
    @property
    def daily_breach_limit(self):
        # Calculate daily breach based on start of day balance
        base_balance = self.start_of_day_balance if self.start_of_day_balance else self.starting_balance
        return base_balance * (1 - (self.tier.daily_loss_pct / 100))

    def __str__(self):
        return f"{self.user.username} - {self.tier.name} ({self.status})"

class Trade(models.Model):
    account = models.ForeignKey(TradingAccount, on_delete=models.CASCADE, related_name='trades')
    symbol = models.CharField(max_length=20)
    trade_type = models.CharField(max_length=4) # "BUY" or "SELL"
    entry_price = models.DecimalField(max_digits=12, decimal_places=5)
    exit_price = models.DecimalField(max_digits=12, decimal_places=5, null=True, blank=True)
    stop_loss = models.DecimalField(max_digits=12, decimal_places=5, null=True, blank=True)
    take_profit = models.DecimalField(max_digits=12, decimal_places=5, null=True, blank=True)
    lot_size = models.DecimalField(max_digits=8, decimal_places=2, default=1.00)
    profit_loss = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    is_open = models.BooleanField(default=True)
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.trade_type} {self.lot_size} {self.symbol} - {'OPEN' if self.is_open else 'CLOSED'} ({self.profit_loss})"
