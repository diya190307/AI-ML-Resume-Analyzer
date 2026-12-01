
from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_resume, name='upload_resume'),
    path('history/', views.resume_history, name='resume_history'),
    path('dashboard/', views.resume_history, name='dashboard'),
    path('history/<int:resume_id>/', views.view_resume_review, name='view_resume_review'),
    path('delete/<int:resume_id>/', views.delete_resume, name='delete_resume'),
    path('download/<int:resume_id>/', views.download_resume, name='download_resume'),

    # Download PDF Analysis Report
    path(
        'download-report/<int:resume_id>/',
        views.download_analysis_pdf,
        name='download_analysis_pdf'
    ),
]
