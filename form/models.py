from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class PatientInfo(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    date_time = models.DateTimeField()
    referral = models.CharField(max_length=100)
    address = models.TextField()
    pharmacy = models.CharField(max_length=100, blank=True, null=True)  
    age = models.IntegerField()

    def __str__(self):
        return f"{self.first_name} {self.last_name}" 