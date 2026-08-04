from django.contrib import admin
from .models import register, Train

# 1. User Register Custom View Layout Setup
@admin.register(register)
class RegisterAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'first_name', 'last_name', 'email')
    search_fields = ('user_name', 'email')

# 2. Train Master Custom Columns Management Interface
@admin.register(Train)
class TrainAdmin(admin.ModelAdmin):
    list_display = ('train_number', 'train_name', 'source', 'destination', 'ticket_price')
    search_fields = ('train_number', 'train_name', 'source', 'destination')
    list_filter = ('source', 'destination')