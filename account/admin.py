from django.contrib import admin
from .models import Account

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('name', 'rollno', 'email')
    search_fields = ('name', 'rollno', 'email')
