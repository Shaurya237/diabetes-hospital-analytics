
from django.contrib import admin
from django.urls import path

from analytics import views
from analytics import numpy_views
from analytics import unit2_views
from analytics import visualization_views
from analytics import pandas_views


urlpatterns = [
    path("admin/", admin.site.urls),

    # Main Dashboard
    path("", views.home, name="home"),

    # Patient Explorer
    path("patients/", views.patient_explorer, name="patient_explorer"),

    # Existing Analysis Pages
    path("readmission-analysis/", views.readmission_analysis, name="readmission_analysis"),
    path("treatment-analysis/", views.treatment_analysis, name="treatment_analysis"),
    path("hospital-stay-analysis/", views.hospital_stay_analysis, name="hospital_stay_analysis"),

    # Unit I - NumPy
    path("numpy-analysis/", numpy_views.numpy_analysis, name="numpy_analysis"),

    # Unit II - Python Development
    path("python-development/", unit2_views.python_development, name="python_development"),

    # Unit IV - Pandas
    path("pandas-analysis/", pandas_views.pandas_analysis, name="pandas_analysis"),

    # Unit V - Data Visualization
    path("visualization-gallery/", visualization_views.visualization_gallery, name="visualization_gallery"),
]
