from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import Kabkota, Kecamatan, Provinsi

PROVINCE_CAPITALS_BY_ID = {
    11: 'BANDA ACEH',
    12: 'MEDAN',
    13: 'PADANG',
    14: 'PEKANBARU',
    15: 'JAMBI',
    16: 'PALEMBANG',
    17: 'BENGKULU',
    18: 'BANDAR LAMPUNG',
    19: 'PANGKALPINANG',
    21: 'TANJUNG PINANG',
    31: 'JAKARTA',
    32: 'BANDUNG',
    33: 'SEMARANG',
    34: 'YOGYAKARTA',
    35: 'SURABAYA',
    36: 'SERANG',
    51: 'DENPASAR',
    52: 'MATARAM',
    53: 'KUPANG',
    61: 'PONTIANAK',
    62: 'PALANGKA RAYA',
    63: 'BANJARMASIN',
    64: 'SAMARINDA',
    65: 'TANJUNG SELOR',
    71: 'MANADO',
    72: 'PALU',
    73: 'MAKASSAR',
    74: 'KENDARI',
    75: 'GORONTALO',
    76: 'MAMUJU',
    81: 'AMBON',
    82: 'SOFIFI',
    91: 'MANOKWARI',
    92: 'MANOKWARI',
    94: 'JAYAPURA',
}

PROVINCE_CAPITALS_BY_NAME = {
    'ACEH': 'BANDA ACEH',
    'SUMATERA UTARA': 'MEDAN',
    'SUMATERA BARAT': 'PADANG',
    'RIAU': 'PEKANBARU',
    'JAMBI': 'JAMBI',
    'SUMATERA SELATAN': 'PALEMBANG',
    'BENGKULU': 'BENGKULU',
    'LAMPUNG': 'BANDAR LAMPUNG',
    'KEPULAUAN BANGKA BELITUNG': 'PANGKALPINANG',
    'KEPULAUAN RIAU': 'TANJUNG PINANG',
    'DKI JAKARTA': 'JAKARTA',
    'JAWA BARAT': 'BANDUNG',
    'JAWA TENGAH': 'SEMARANG',
    'DI YOGYAKARTA': 'YOGYAKARTA',
    'JAWA TIMUR': 'SURABAYA',
    'BANTEN': 'SERANG',
    'BALI': 'DENPASAR',
    'NUSA TENGGARA BARAT': 'MATARAM',
    'NUSA TENGGARA TIMUR': 'KUPANG',
    'KALIMANTAN BARAT': 'PONTIANAK',
    'KALIMANTAN TENGAH': 'PALANGKA RAYA',
    'KALIMANTAN SELATAN': 'BANJARMASIN',
    'KALIMANTAN TIMUR': 'SAMARINDA',
    'KALIMANTAN UTARA': 'TANJUNG SELOR',
    'SULAWESI UTARA': 'MANADO',
    'SULAWESI TENGAH': 'PALU',
    'SULAWESI SELATAN': 'MAKASSAR',
    'SULAWESI TENGGARA': 'KENDARI',
    'GORONTALO': 'GORONTALO',
    'SULAWESI BARAT': 'MAMUJU',
    'MALUKU': 'AMBON',
    'MALUKU UTARA': 'SOFIFI',
    'PAPUA BARAT': 'MANOKWARI',
    'PAPUA': 'JAYAPURA',
}


def get_province_capital(province: Provinsi) -> str:
    """Return provincial capital name from ID or name mapping."""
    name_upper = (province.name or '').strip().upper()
    if name_upper in PROVINCE_CAPITALS_BY_NAME:
        return PROVINCE_CAPITALS_BY_NAME[name_upper]
    return PROVINCE_CAPITALS_BY_ID.get(province.id, '-')


def _has_valid_coords(lat: float, lng: float) -> bool:
    return bool(lat and lng and lat != 0 and lng != 0)


def dashboard_view(request):
    """Render main WebGIS analysis dashboard page."""
    provinces = Provinsi.objects.order_by('name')
    return render(request, 'petaindonesia/dashboard.html', {
        'provinces': provinces,
    })


def api_kabkota_by_provinsi(request):
    """Return JSON list of Kabupaten/Kota filtered by province_id."""
    province_id = request.GET.get('province_id')
    if not province_id:
        return JsonResponse({'kabkota': []})

    kabkota = list(
        Kabkota.objects.filter(province_id=province_id)
        .order_by('name')
        .values('id', 'name')
    )
    return JsonResponse({'kabkota': kabkota})


def api_dashboard_data(request):
    """Return KPI, Chart, Map markers, and Table data filtered by province/kabkota."""
    province_id = request.GET.get('province_id')
    kabkota_id = request.GET.get('kabkota_id')

    if kabkota_id:
        kabkota = get_object_or_404(
            Kabkota.objects.select_related('province'),
            id=kabkota_id,
        )
        kecamatan_qs = Kecamatan.objects.filter(regency_id=kabkota.id).order_by('name')
        total_kecamatan = kecamatan_qs.count()

        kpi = {
            'total_provinsi': 1,
            'total_kabkota': 1,
            'total_kecamatan': total_kecamatan,
        }

        chart = {
            'title': f'Jumlah Kecamatan di {kabkota.name}',
            'labels': [kabkota.name],
            'values': [total_kecamatan],
        }

        markers = [
            {
                'id': k.id,
                'name': k.name,
                'lat': k.latitude,
                'lng': k.longitude,
                'level': 'Kecamatan',
                'parent_name': kabkota.name,
            }
            for k in kecamatan_qs
            if _has_valid_coords(k.latitude, k.longitude)
        ]
        if not markers and _has_valid_coords(kabkota.latitude, kabkota.longitude):
            markers = [{
                'id': kabkota.id,
                'name': kabkota.name,
                'lat': kabkota.latitude,
                'lng': kabkota.longitude,
                'level': 'Kabupaten/Kota',
                'parent_name': kabkota.province.name,
            }]

        capital = get_province_capital(kabkota.province)
        table = [
            {
                'id': k.id,
                'nama_wilayah': k.name,
                'wilayah_induk': kabkota.name,
                'ibu_kota_provinsi': capital,
                'provinsi': kabkota.province.name,
            }
            for k in kecamatan_qs
        ]

    elif province_id:
        prov = get_object_or_404(Provinsi, id=province_id)
        kabkota_annotated = (
            Kabkota.objects.filter(province_id=prov.id)
            .annotate(total_kecamatan=Count('kecamatan'))
            .order_by('-total_kecamatan', 'name')
        )
        top_kabkota = list(kabkota_annotated[:10])
        kabkota_list = list(Kabkota.objects.filter(province_id=prov.id).order_by('name'))

        kpi = {
            'total_provinsi': 1,
            'total_kabkota': len(kabkota_list),
            'total_kecamatan': Kecamatan.objects.filter(regency__province_id=prov.id).count(),
        }

        chart = {
            'title': f'10 Kabupaten/Kota dengan Kecamatan Terbanyak ({prov.name})',
            'labels': [k.name for k in top_kabkota],
            'values': [k.total_kecamatan for k in top_kabkota],
        }

        markers = [
            {
                'id': k.id,
                'name': k.name,
                'lat': k.latitude,
                'lng': k.longitude,
                'level': 'Kabupaten/Kota',
                'parent_name': prov.name,
            }
            for k in kabkota_list
            if _has_valid_coords(k.latitude, k.longitude)
        ]

        capital = get_province_capital(prov)
        table = [
            {
                'id': k.id,
                'nama_wilayah': k.name,
                'wilayah_induk': prov.name,
                'ibu_kota_provinsi': capital,
                'provinsi': prov.name,
            }
            for k in kabkota_list
        ]

    else:
        top_provinces = list(
            Provinsi.objects.annotate(total_kabkota=Count('kabkota'))
            .order_by('-total_kabkota', 'name')[:10]
        )
        provinces_list = list(Provinsi.objects.order_by('name'))

        kpi = {
            'total_provinsi': len(provinces_list),
            'total_kabkota': Kabkota.objects.count(),
            'total_kecamatan': Kecamatan.objects.count(),
        }

        chart = {
            'title': '10 Provinsi dengan Kabupaten/Kota Terbanyak',
            'labels': [p.name for p in top_provinces],
            'values': [p.total_kabkota for p in top_provinces],
        }

        markers = [
            {
                'id': p.id,
                'name': p.name,
                'lat': p.latitude,
                'lng': p.longitude,
                'level': 'Provinsi',
                'parent_name': 'Indonesia',
            }
            for p in provinces_list
            if _has_valid_coords(p.latitude, p.longitude)
        ]

        table = [
            {
                'id': p.id,
                'nama_wilayah': p.name,
                'wilayah_induk': '-',
                'ibu_kota_provinsi': get_province_capital(p),
                'provinsi': p.name,
            }
            for p in provinces_list
        ]

    return JsonResponse({
        'kpi': kpi,
        'chart': chart,
        'markers': markers,
        'table': table,
    })
