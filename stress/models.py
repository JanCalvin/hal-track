from django.db import models
from django.utils.translation import gettext_lazy as _
# Create your models here.
class Divisi(models.Model) :
    id_divisi = models.AutoField(primary_key=True)
    nama_divisi = models.CharField(max_length=100)

    def __str__ (self) : 
        return f'{self.nama_divisi}'
    
class Pegawai(models.Model) :
    id_pegawai = models.AutoField(primary_key=True)
    nama_pegawai = models.CharField(max_length=100)
    divisi = models.ForeignKey(Divisi,on_delete=models.CASCADE)
    posisi = models.CharField(max_length=100)
    email = models.EmailField()
    username = models.CharField(max_length=100)
    def __str__ (self) : 
        return f'{self.nama_pegawai}-{self.divisi}'
    
class Objektif(models.Model) :
    id_objektif = models.AutoField(primary_key=True)
    nama_pegawai = models.ForeignKey(Pegawai, on_delete=models.CASCADE)
    tanggal_assesment = models.DateField(auto_now_add=True)
    index = models.FloatField()
    avg_rr_interval = models.FloatField()
    avg_heart_rate = models.FloatField()
    def __str__ (self) : 
        return f'{self.nama_pegawai}-{self.index}'
    
class Subjektif(models.Model) :
    id_subjektif = models.AutoField(primary_key=True)
    nama_pegawai = models.ForeignKey(Pegawai, on_delete=models.CASCADE)
    tanggal_assesment = models.DateField(auto_now_add=True)
    skor = models.IntegerField()
    skor_anxiety = models.IntegerField()
    skor_depresi = models.IntegerField()

    def __str__ (self) : 
        return f'{self.nama_pegawai}-{self.skor}'
