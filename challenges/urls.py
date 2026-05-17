from django.urls import path
from . import views

urlpatterns = [
    path('', views.challenge_list, name='challenges'),
    path('checkout/<int:tier_id>/', views.challenge_checkout, name='challenge_checkout'),
    path('checkout/<int:tier_id>/process/', views.mock_payment_process, name='mock_payment_process'),
    path('analytics/<int:account_id>/', views.challenge_analytics, name='challenge_analytics'),
    path('terminal/<int:account_id>/', views.trading_terminal, name='trading_terminal'),
    path('execute/<int:account_id>/', views.execute_trade, name='execute_trade'),
    path('terminal/<int:account_id>/updates/', views.terminal_updates, name='terminal_updates'),
]
