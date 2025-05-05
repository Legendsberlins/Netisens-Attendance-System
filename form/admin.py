import csv
from django.http import HttpResponse
from django.contrib import admin
from .models import PatientInfo 
from django.contrib import admin
from django.contrib.auth.models import User

def export_as_csv(modeladmin, request, queryset):
    # Check if queryset is empty
    if not queryset:
        modeladmin.message_user(request, "No items selected to export.", level='error')
        return HttpResponse(status=200)

    # Gather model field names
    meta = modeladmin.model._meta
    field_names = [field.name for field in meta.fields]

    # Prepare CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename={meta}.csv'
    writer = csv.writer(response)

    # Write headers
    writer.writerow(field_names)

    # Write data rows
    for obj in queryset:
        writer.writerow([getattr(obj, field) for field in field_names])

    return response

export_as_csv.short_description = "Export selected to CSV"

@admin.register(PatientInfo)
class PatientAdmin(admin.ModelAdmin):
    actions = [export_as_csv]
    ordering = ['date_time']

admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'date_joined']
    actions = [export_as_csv]
    ordering = ['date_joined']

