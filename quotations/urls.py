from django.urls import path
from . import views

urlpatterns = [
    path('generate-pdf/<int:quotation_id>/', views.generate_quotation_pdf, name='generate_pdf'),
]