from django.urls import path
from . import views

urlpatterns = [
    path('planner/', views.planner_dashboard, name='planner'),
    path('planner/personal/', views.planner_personal, name='planner_personal'),
    path('planner/prop-firms/', views.planner_prop_firms, name='planner_prop_firms'),
    path('planner/withdrawal/', views.planner_withdrawal, name='planner_withdrawal'),
    path('planner/finance/', views.planner_finance, name='planner_finance'),
    path('market/', views.market_analysis, name='market_analysis'),
]
