from django.contrib import admin
from .models import Job, JobApplication


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'created_at')
    search_fields = ('title', 'company')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'full_name',
        'email',
        'job',
        'status',
        'applied_at'
    )

    list_filter = ('status', 'job')
    search_fields = ('full_name', 'email')
    list_editable = ('status',)   # ✅ change status directly
    ordering = ('-applied_at',)
