from django.urls import path  # <--- This is the missing line
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('analyze/', views.upload_and_process, name='upload_and_process'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('result/<int:session_id>/', views.result_view, name='result_view'),
    path('delete/<int:session_id>/', views.delete_session, name='delete_session'),
    path('download-pdf/<int:session_id>/', views.download_summary_pdf, name='download_summary_pdf'),
    path('about/', views.about, name='about'),
]