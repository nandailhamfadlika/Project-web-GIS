from django.contrib import admin
from .models import Provinsi, Kabkota, Kecamatan


@admin.register(Provinsi)
class ProvinsiAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'alt_name', 'latitude', 'longitude')
    search_fields = ('id', 'name', 'alt_name')
    ordering = ('id',)


@admin.register(Kabkota)
class KabkotaAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'province', 'latitude', 'longitude')
    list_filter = ('province',)
    search_fields = ('id', 'name', 'alt_name')
    ordering = ('id',)


@admin.register(Kecamatan)
class KecamatanAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'regency', 'latitude', 'longitude')
    list_filter = ('regency__province',)
    search_fields = ('id', 'name')
    ordering = ('id',)
