from django.urls import path
from . import views

urlpatterns = [
        path('',views.login_view, name='login'),
        path('dashboard',views.dashboard_view, name='dashboard'),
        path('create_acc',views.create_acc,name="create_acc"),
        path('performlogin',views.perform_login,name="performlogin"),
        path('performlogout',views.perform_logout,name="performlogout"),
        path('read_stress_subjektif',views.read_stress_subjektif,name="read_stress_subjektif"),
        path('read_stress_objektif',views.read_stress_objektif,name="read_stress_objektif"),
        path('read_subjektif<str:id>',views.read_subjektif,name="read_subjektif"),
        path('read_objektif<str:id>',views.read_objektif,name="read_objektif"),
        path('divisi_create',views.divisi_create,name="create_divisi"),
        path('divisi_read',views.divisi_list,name="read_divisi"),
        path('update_divisi<str:id>',views.divisi_update,name="update_divisi"),
        path('delete_divisi<str:id>',views.divisi_delete,name="delete_divisi"),
        path('pegawaibydivisi<str:id>',views.list_pegawai_by_divisi,name="pegawaibydivisi"),
]