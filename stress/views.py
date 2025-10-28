from django.shortcuts import render
from django.shortcuts import render, redirect
from . import models
from datetime import datetime
import calendar
# from .decorators import role_required
from django.http import HttpResponse,JsonResponse
from django.contrib import messages
from django.contrib.auth import login , logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User, Group
# from .decorators import role_required
from django.forms import DateInput
from django.db.models import F,Q,Sum,Value,Count,Avg
import math
from django.template.loader import render_to_string
import tempfile
from django.urls import reverse 
# from weasyprint import HTML
from django.utils import timezone
from dateutil.relativedelta import relativedelta
import openpyxl
from openpyxl.styles import Font, Alignment,PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.styles import Border, Side
from django.db import connection
from types import SimpleNamespace
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
import json
# Create your views here.
def create_acc(request) :
    if request.method == "POST":
        username = request.POST.get("username")
        email = None
        password = request.POST.get("password")

        # cek kalau username sudah ada
        if User.objects.filter(username=username).exists():
            messages.error('Username sudah ada!')
            return render(request, "register_hr.html")

        # buat user baru
        user = User.objects.create_user(username=username, password=password, email=email)

        # ambil atau buat group HR
        hr_group, created = Group.objects.get_or_create(name="HR")

        # masukkan user ke group HR
        user.groups.add(hr_group)

        # redirect ke login atau dashboard
        return redirect("login")  # ganti 'login' sesuai url name project kamu
    else :
            return render(request, "login/create_acc.html")
def login_view(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name='HR').exists():
            return redirect('dashboard')
        else :

            return render(request, "login/login.html")  
    else:
        return render(request, "login/login.html")

def perform_login(request):
    if request.method != "POST":
        return HttpResponse("Method not Allowed")
    else:
        username_login = request.POST.get('username')
        password_login = request.POST.get('password')
        user_obj = authenticate(request, username=username_login, password=password_login)

        if user_obj is not None:
            login(request, user_obj)
            messages.success(request, "Login success")

            if user_obj.groups.filter(name='HR').exists():
                return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password!")
            return redirect("login")

def logout_view(request):
    logout(request)
    messages.info(request, "Successfully logged out")
    return redirect('login')

def perform_logout(request):
    logout(request)
    return redirect("login")

@login_required
def dashboard_view(request):
    all_divisions = models.Divisi.objects.all().order_by('nama_divisi')
    overall_objective = models.Objektif.objects.filter(index__isnull=False).values('tanggal_assesment').annotate(
        avg_score=Avg('index')
    ).order_by('tanggal_assesment')
    overall_subjective = models.Subjektif.objects.filter(skor__isnull=False).values('tanggal_assesment').annotate(
        avg_score=Avg('skor')
    ).order_by('tanggal_assesment')
    overall_anxiety = models.Subjektif.objects.filter(skor_anxiety__isnull=False).values('tanggal_assesment').annotate(
        avg_score=Avg('skor_anxiety')
    ).order_by('tanggal_assesment')
    overall_depresi = models.Subjektif.objects.filter(skor_depresi__isnull=False).values('tanggal_assesment').annotate(
        avg_score=Avg('skor_depresi')
    ).order_by('tanggal_assesment')
    
    
    dashboard_data = {}

    dashboard_data['Company_Overall'] = {
        'id': 0, 
        'nama_divisi': 'Overall Company',
        'objective': [
            {'date': item['tanggal_assesment'].strftime('%Y-%m-%d'), 'score': round(item['avg_score'], 2)}
            for item in overall_objective
        ],
        'subjective': [
            {'date': item['tanggal_assesment'].strftime('%Y-%m-%d'), 'score': round(item['avg_score'], 2)}
            for item in overall_subjective
        ],
        'anxiety': [
            {'date': item['tanggal_assesment'].strftime('%Y-%m-%d'), 'score': round(item['avg_score'], 2)}
            for item in overall_anxiety
        ],
        'depresi': [
            {'date': item['tanggal_assesment'].strftime('%Y-%m-%d'), 'score': round(item['avg_score'], 2)}
            for item in overall_depresi
        ],
    }
    
    objective_data_agg = models.Objektif.objects.annotate(
        divisi_id=F('nama_pegawai__divisi__id_divisi'),
        divisi_name=F('nama_pegawai__divisi__nama_divisi')
    ).values('divisi_id', 'divisi_name', 'tanggal_assesment').annotate(
        avg_score=Avg('index')
    ).order_by('divisi_id', 'tanggal_assesment')

    subjective_data_agg = models.Subjektif.objects.annotate(
        divisi_id=F('nama_pegawai__divisi__id_divisi'),
        divisi_name=F('nama_pegawai__divisi__nama_divisi')
    ).values('divisi_id', 'divisi_name', 'tanggal_assesment').annotate(
        avg_score=Avg('skor')
    ).order_by('divisi_id', 'tanggal_assesment')

    anxiety_data_agg = models.Subjektif.objects.filter(skor_anxiety__isnull=False).annotate(
        divisi_id=F('nama_pegawai__divisi__id_divisi'),
    ).values('divisi_id', 'tanggal_assesment').annotate(
        avg_score=Avg('skor_anxiety')
    ).order_by('divisi_id', 'tanggal_assesment')

    depresi_data_agg = models.Subjektif.objects.filter(skor_depresi__isnull=False).annotate(
        divisi_id=F('nama_pegawai__divisi__id_divisi'),
    ).values('divisi_id', 'tanggal_assesment').annotate(
        avg_score=Avg('skor_depresi')
    ).order_by('divisi_id', 'tanggal_assesment')

    for divisi in all_divisions:
        divisi_name = divisi.nama_divisi
        divisi_id = divisi.id_divisi
        
        dashboard_data[divisi_name] = {
            'id': divisi_id,
            'nama_divisi': divisi_name,
            'objective': [],
            'subjective': [],
            'anxiety': [],
            'depresi': [],
        }

        obj_filtered = [item for item in objective_data_agg if item['divisi_id'] == divisi_id and item['avg_score'] is not None]
        for item in obj_filtered:
            dashboard_data[divisi_name]['objective'].append({
                'date': item['tanggal_assesment'].strftime('%Y-%m-%d'),
                'score': round(item['avg_score'], 2)
            })

        subj_filtered = [item for item in subjective_data_agg if item['divisi_id'] == divisi_id and item['avg_score'] is not None]
        for item in subj_filtered:
            dashboard_data[divisi_name]['subjective'].append({
                'date': item['tanggal_assesment'].strftime('%Y-%m-%d'),
                'score': round(item['avg_score'], 2)
            })
        anx_filtered = [item for item in anxiety_data_agg if item['divisi_id'] == divisi_id and item['avg_score'] is not None]
        for item in anx_filtered:
            dashboard_data[divisi_name]['anxiety'].append({
                'date': item['tanggal_assesment'].strftime('%Y-%m-%d'),
                'score': round(item['avg_score'], 2)
            })
        dep_filtered = [item for item in depresi_data_agg if item['divisi_id'] == divisi_id and item['avg_score'] is not None]
        for item in dep_filtered:
            dashboard_data[divisi_name]['depresi'].append({
                'date': item['tanggal_assesment'].strftime('%Y-%m-%d'),
                'score': round(item['avg_score'], 2)
            })

    context = {
        'dashboard_data_json': json.dumps(dashboard_data), 
        'all_divisions': all_divisions,
    }

    return render(request, 'dashboard/dashboard.html', context)

@login_required
def read_stress_subjektif2(request) :
    divisiobj = models.Divisi.objects.all()
    filter_divisi = request.GET.get('divisi','')
    bulan = request.GET.get('bulan','')
    if filter_divisi == 'kosong' or filter_divisi == '' :
        if bulan == '' :
            subjektifobj = models.Subjektif.objects.all().order_by('tanggal_assesment')
        else :
            year, month = map(int, bulan.split('-'))
            tanggal_mulai = datetime(year, month, 1)
            tanggal_akhir = datetime(year, month, calendar.monthrange(year, month)[1])
            subjektifobj = models.Subjektif.objects.filter(tanggal_assesment__range = (tanggal_mulai,tanggal_akhir)).order_by('tanggal_assesment')

    else :
        if bulan == '' :
            subjektifobj = models.Subjektif.objects.filter(nama_pegawai__divisi__id_divisi = filter_divisi).order_by('tanggal_assesment')
        else :
            subjektifobj = models.Subjektif.objects.filter(nama_pegawai__divisi__id_divisi = filter_divisi,tanggal_assesment__range = (tanggal_mulai,tanggal_akhir)).order_by('tanggal_assesment')

    return render(request,'monitoring/monitoring_s.html',{
        'subjektifobj': subjektifobj,
        'bulan': bulan,
        'divisiobj': divisiobj,
        
        })
@login_required
def read_stress_subjektif(request) :
    divisiobj = models.Divisi.objects.all()
    filter_divisi = request.GET.get('divisi','')
    bulan = request.GET.get('bulan','')
    if filter_divisi == 'kosong' or filter_divisi == '' :
        if bulan == '' :
            subjektifobj = models.Subjektif.objects.all().order_by('nama_pegawai','tanggal_assesment').distinct('nama_pegawai')
        else :
            year, month = map(int, bulan.split('-'))
            tanggal_mulai = datetime(year, month, 1)
            tanggal_akhir = datetime(year, month, calendar.monthrange(year, month)[1])
            subjektifobj = models.Subjektif.objects.filter(tanggal_assesment__range = (tanggal_mulai,tanggal_akhir)).order_by('tanggal_assesment').distinct('nama_pegawai')

    else :
        if bulan == '' :
            subjektifobj = models.Subjektif.objects.filter(nama_pegawai__divisi__id_divisi = filter_divisi).order_by('tanggal_assesment').distinct('nama_pegawai')
        else :
            subjektifobj = models.Subjektif.objects.filter(nama_pegawai__divisi__id_divisi = filter_divisi,tanggal_assesment__range = (tanggal_mulai,tanggal_akhir)).order_by('tanggal_assesment').distinct('nama_pegawai')

    return render(request,'monitoring/monitoring_s.html',{
        'subjektifobj': subjektifobj,
        'bulan': bulan,
        'divisiobj': divisiobj,
        
        })
@login_required
def read_stress_objektif(request) :
    divisiobj = models.Divisi.objects.all()
    filter_divisi = request.GET.get('divisi','')
    bulan = request.GET.get('bulan','')
    if filter_divisi == 'kosong' or filter_divisi == '' :
        if bulan == '' :
            objektifobj = models.Objektif.objects.all().order_by('nama_pegawai','tanggal_assesment').distinct('nama_pegawai')
        else :
            year, month = map(int, bulan.split('-'))
            tanggal_mulai = datetime(year, month, 1)
            tanggal_akhir = datetime(year, month, calendar.monthrange(year, month)[1])
            objektifobj = models.Objektif.objects.filter(tanggal_assesment__range = (tanggal_mulai,tanggal_akhir)).order_by('nama_pegawai','tanggal_assesment').distinct('nama_pegawai')

    else :
        if bulan == '' :
            objektifobj = models.Objektif.objects.filter(nama_pegawai__divisi__id_divisi = filter_divisi).order_by('nama_pegawai','tanggal_assesment').distinct('nama_pegawai')
        else :
            objektifobj = models.Objektif.objects.filter(nama_pegawai__divisi__id_divisi = filter_divisi,tanggal_assesment__range = (tanggal_mulai,tanggal_akhir)).order_by('nama_pegawai','tanggal_assesment').distinct('nama_pegawai')

    return render(request,'monitoring/monitoring_o.html',{
        'objektifobj': objektifobj,
        'bulan': bulan,
        'divisiobj': divisiobj,
        
        })
@login_required
def read_subjektif(request,id) :
    getsubjektif = models.Subjektif.objects.filter(nama_pegawai__id_pegawai = id, skor__isnull=False).order_by('tanggal_assesment')
    getsubjektif2 = models.Subjektif.objects.filter(nama_pegawai__id_pegawai = id, skor_anxiety__isnull=False).order_by('tanggal_assesment')
    getsubjektif3 = models.Subjektif.objects.filter(nama_pegawai__id_pegawai = id, skor_depresi__isnull=False).order_by('tanggal_assesment')
    skor = list(getsubjektif.values_list('skor',flat = True))
    skor_anxiety = list(getsubjektif2.values_list('skor_anxiety',flat = True))
    skor_depresi = list(getsubjektif3.values_list('skor_depresi',flat = True))
    tanggal_assesment = getsubjektif.values_list('tanggal_assesment',flat = True)
    allskor = models.Subjektif.objects.filter(nama_pegawai__id_pegawai = id).order_by('tanggal_assesment')
    list_tgl = []
    list_tgl = [i.strftime('%Y-%m-%d') for i in tanggal_assesment]
    print(skor)
    print(list_tgl)
    return render(request,'subjektif/subjektif.html', {
        'skor' : json.dumps(skor),
        'skor_anxiety' : json.dumps(skor_anxiety),
        'skor_depresi' : json.dumps(skor_depresi),
        'tanggal_assesment' : json.dumps(list_tgl),
        'subjektifobj' : getsubjektif,
        'anxiety' : skor_anxiety,
        'depresi' : skor_depresi,
        'allskor' :allskor
    })
@login_required
def read_objektif(request,id) :
    getobjektif = models.Objektif.objects.filter(nama_pegawai__id_pegawai = id, index__isnull=False).order_by('tanggal_assesment')

    index = list(getobjektif.values_list('index',flat = True))
    tanggal_assesment = getobjektif.values_list('tanggal_assesment',flat = True)
    list_tgl = []
    list_tgl = [i.strftime('%Y-%m-%d') for i in tanggal_assesment]
    print(index)
    print(list_tgl)
    return render(request,'objektif/objektif.html', {
        'index' : json.dumps(index),
        'tanggal_assesment' : json.dumps(list_tgl),
        'objektifobj': getobjektif,
    })

@login_required
def divisi_create(request):
    if request.method == "GET":
        return render(request, 'divisi/create_divisi.html')
    else:
        nama_divisi = request.POST["nama_divisi"].lower()
        divisi_obj = models.Divisi.objects.filter(nama_divisi=nama_divisi)

        if divisi_obj.exists():
            messages.error(request, "Divisi name already exists!")
            return redirect("read_divisi")

        data = models.Divisi(
            nama_divisi=nama_divisi,
        )
        data.save()

        messages.success(request, "Divisi successfully added!")
        return redirect("read_divisi")

@login_required
def divisi_list(request):
    divisi_list = models.Divisi.objects.all().order_by('nama_divisi')
    
    context = {
        'divisi_list': divisi_list
    }
    return render(request, 'divisi/read_divisi.html', context)

@login_required
def divisi_update(request,id):
    try:
        divisi_obj = models.Divisi.objects.get(id_divisi=id)
    except models.Divisi.DoesNotExist:
        messages.error(request, "Divisi not found!")
        return redirect('read_divisi') 

    if request.method == "GET":
        return render(request, 'divisi/update_divisi.html', {
            'divisi_obj': divisi_obj,
        })
    else:
        nama_divisi = request.POST["nama_divisi"].lower()
        if models.Divisi.objects.filter(nama_divisi=nama_divisi).exclude(id_divisi=id).exists():
            messages.error(request, "Divisi name already exists!")
            return render(request, 'divisi/update_divisi.html', {
                'divisi_obj': divisi_obj,
            })

        divisi_obj.nama_divisi = nama_divisi
        divisi_obj.save()

        messages.success(request, "Divisi successfully updated!")
        return redirect('read_divisi') 

@login_required
def divisi_delete(request,id):
    divisi_obj = models.Divisi.objects.get(id_divisi=id)
    name = divisi_obj.nama_divisi
    divisi_obj.delete()
    
    messages.success(request, f"Divisi '{name}' successfully deleted!")
    return redirect('read_divisi')

@login_required
def list_pegawai_by_divisi(request,id):
    divisi = models.Divisi.objects.filter(id_divisi=id)
    pegawai_list = models.Pegawai.objects.filter(divisi__id_divisi=id).order_by('nama_pegawai')
    context = {
        'divisi': divisi,
        'pegawai_list': pegawai_list
    }
    return render(request, 'divisi/pegawai_by_divisi.html', context)