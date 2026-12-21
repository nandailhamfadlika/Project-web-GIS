from django.urls import path
from . import views, view_peta, view_dashboard

urlpatterns = [
    path('', views.index, name='index'),
    path('welcome/', views.welcome, name='welcome'),
    path('dashboard/', view_dashboard.dashboard_view, name='dashboard'),
    path('api/dashboard/kabkota/', view_dashboard.api_kabkota_by_provinsi, name='api_dashboard_kabkota'),
    path('api/dashboard/data/', view_dashboard.api_dashboard_data, name='api_dashboard_data'),
    path('petasatu/', view_peta.petasatu, name='petasatu'),
    path('petadua/', view_peta.petadua, name='petadua'),
    path('peta01.html', view_peta.peta01, name='peta01'),
    path('peta01/', view_peta.peta01),
    path('peta02.html', view_peta.peta02, name='peta02'),
    path('peta02/', view_peta.peta02),
    path('peta03.html', view_peta.peta03, name='peta03'),
    path('peta03/', view_peta.peta03),
    path('kampus_nf/', view_peta.peta03, name='kampus_nf'),
    path('petaindonesia/kampus_nf/', view_peta.peta03),
    path('petaindonesia/provinsi/', view_peta.peta_provinsi, name='peta_provinsi'),
    path('provinsi/', view_peta.peta_provinsi),
    path('petaindonesia/petani_jawa/', view_peta.petani_jawa, name='petani_jawa'),
    path('petani_jawa/', view_peta.petani_jawa),
]
