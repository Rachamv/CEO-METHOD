from django.contrib import admin
from .models import ChallengeTier, TradingAccount, Trade

class TradeInline(admin.TabularInline):
    model = Trade
    extra = 0
    readonly_fields = ('symbol', 'trade_type', 'entry_price', 'exit_price', 'lot_size', 'profit_loss', 'is_open', 'opened_at', 'closed_at')
    can_delete = False
    
    # We don't want admins creating mock trades manually here
    def has_add_permission(self, request, obj=None):
        return False

@admin.register(ChallengeTier)
class ChallengeTierAdmin(admin.ModelAdmin):
    list_display = ('name', 'account_size', 'profit_target_pct', 'max_drawdown_pct', 'daily_loss_pct', 'price')
    search_fields = ('name',)

@admin.register(TradingAccount)
class TradingAccountAdmin(admin.ModelAdmin):
    list_display = ('user', 'tier', 'status', 'starting_balance', 'current_balance', 'get_pnl', 'created_at')
    list_filter = ('status', 'tier')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('user', 'tier', 'starting_balance', 'current_balance', 'high_water_mark', 'created_at', 'updated_at', 'get_pnl')
    inlines = [TradeInline]
    
    fieldsets = (
        ('Account Info', {
            'fields': ('user', 'tier', 'status')
        }),
        ('Financial Performance (Read-Only)', {
            'fields': ('starting_balance', 'current_balance', 'high_water_mark', 'get_pnl')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def get_pnl(self, obj):
        pnl = obj.current_balance - obj.starting_balance
        return f"${pnl:,.2f}"
    get_pnl.short_description = 'Net P&L'

@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = ('account', 'symbol', 'trade_type', 'lot_size', 'entry_price', 'exit_price', 'profit_loss', 'is_open', 'opened_at', 'closed_at')
    list_filter = ('is_open', 'trade_type', 'symbol')
    search_fields = ('account__user__username', 'account__user__email', 'symbol')
    readonly_fields = ('account', 'symbol', 'trade_type', 'entry_price', 'exit_price', 'lot_size', 'profit_loss', 'is_open', 'opened_at', 'closed_at')
    ordering = ('-opened_at',)
    
    def has_add_permission(self, request):
        # Admins shouldn't manually forge trades for simulation integrity
        return False
