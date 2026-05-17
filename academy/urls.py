from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('<int:course_id>/', views.course_detail, name='course_detail'),
    path('lesson/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'),
    path('lesson/<int:lesson_id>/complete/', views.toggle_lesson_completion, name='toggle_lesson_completion'),
    path('patterns/', views.chart_patterns, name='chart_patterns'),
    path('api/ask-claude/', views.ai_proxy, name='ai_proxy'),
]
