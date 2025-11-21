from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser

# 🔸 Custom User Model (for login)
class CustomUser(AbstractUser):
    ROLE_CHOICES = [('User','User'),('Worker','Worker'),('Admin','Admin')]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    area = models.CharField(max_length=50, blank=False, null=False)  # only for Worker

class Complaint(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='complaints')
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='complaints/', blank=True, null=True)  # user complaint image
    status = models.CharField(max_length=50, default='Pending')
    assigned_worker = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_complaints')
    finished_image = models.ImageField(upload_to='finished/', blank=True, null=True)  # worker upload image
    admin_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


