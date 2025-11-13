from django.db import models
import uuid

# Create your models here.
class Account(models.Model):
    name=models.CharField(max_length=100)
    rollno=models.CharField(max_length=100, unique=True)
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=250)
    is_verified=models.BooleanField(default=False)  #email verifiaction status
    verification_token=models.UUIDField(default=uuid.uuid4, editable=False)  #unique token for verification

    
    def __str__(self):
        return self.name
    
    
    
    