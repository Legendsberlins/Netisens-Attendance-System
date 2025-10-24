import csv
import calendar
from django.http import HttpResponse
from django.contrib import admin
from .models import StudentInfo 
from django.contrib import admin
from django.contrib.auth.models import User
from io import BytesIO
try:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill, Font, Border, Side, Alignment
    from openpyxl.utils import get_column_letter
except Exception:
    Workbook = None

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

def export_month_pivot_xlsx(modeladmin, request, queryset):
    """Export the month's pivot as a styled XLSX workbook (header fill and borders)."""
    if Workbook is None:
        modeladmin.message_user(request, "openpyxl is not installed. Install openpyxl to enable XLSX export.")
        return None

    if not queryset:
        modeladmin.message_user(request, "No items selected to export.")
        return None

    first = queryset.order_by('date_time').first()
    if not first or not first.date_time:
        modeladmin.message_user(request, "Selected records do not contain date information.")
        return None

    year = first.date_time.year
    month = first.date_time.month
    last_day = calendar.monthrange(year, month)[1] # Returns a tuple of days e.g. (2,31) 0= monday, 6= sunday

    records = StudentInfo.objects.filter(date_time__year=year, date_time__month=month).order_by('first_name', 'last_name', 'date_time')

    # build pivot
    pivot = {}
    for r in records:
        key = (r.first_name.strip(), r.last_name.strip(), r.email.strip() if r.email else '')
        if key not in pivot:
            pivot[key] = {d: [] for d in range(1, last_day+1)} # Creates a nested dict for each student, with each day and attendance
        pivot[key][r.date_time.day].append(r.date_time.strftime('%H:%M'))

    if not pivot:
        modeladmin.message_user(request, f"No records found for {first.date_time.strftime('%B %Y')}.")
        return None

    wb = Workbook()
    ws = wb.active
    ws.title = f"Attendance_{year}_{month}"

    # styles
    header_fill = PatternFill(start_color='0F0626', end_color='0F0626', fill_type='solid')
    header_font = Font(color='E6F9EA', bold=True)
    thin = Side(border_style='thin', color='CCCCCC')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(horizontal='center', vertical='center')

    # top row: Month Year merged across day columns (leave first column for 'Student' and last for 'Presence %')
    month_title = first.date_time.strftime('%B %Y')
    # merge from column 2 (first day) to column last_day+1 (last day)
    start_merge_col = 2
    end_merge_col = last_day + 1
    ws.merge_cells(start_row=1, start_column=start_merge_col, end_row=1, end_column=end_merge_col)
    mt_cell = ws.cell(row=1, column=start_merge_col, value=month_title)
    mt_cell.fill = header_fill
    mt_cell.font = header_font
    mt_cell.border = border
    mt_cell.alignment = center

    # second header row (Student, days, Presence %)
    headers = ['Student'] + [str(d) for d in range(1, last_day+1)] + ['Presence %']
    header_row_idx = 2
    # weekend fill style
    weekend_fill = PatternFill(start_color='FFF2F2F2', end_color='FFF2F2F2', fill_type='solid')
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=header_row_idx, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = center
        # if this is a day column, check weekend and mark
        if col_idx >= 2 and col_idx <= last_day+1:
            day = col_idx - 1
            try:
                import datetime
                weekday = datetime.date(year, month, day).weekday()  # Mon=0..Sun=6
                if weekday >= 5:  # Saturday=5, Sunday=6
                    cell.fill = weekend_fill
            except Exception:
                pass

    # compute total weekdays in the month (exclude Saturdays and Sundays)
    import datetime
    total_weekdays = 0
    for d in range(1, last_day + 1):
        wd = datetime.date(year, month, d).weekday()
        if wd < 5:
            total_weekdays += 1

    # rows (data start after header_row_idx)
    row_idx = header_row_idx + 1
    for key in sorted(pivot.keys(), key=lambda k: (k[1].lower(), k[0].lower())):
        name = f"{key[0]} {key[1]}".strip()
        ws.cell(row=row_idx, column=1, value=name).border = border
        present_days = 0
        present_weekdays = 0
        for d in range(1, last_day+1):
            val = '; '.join(pivot[key].get(d, []))
            # if there's an entry and it's a weekday, count it for presence
            try:
                weekday = datetime.date(year, month, d).weekday()
            except Exception:
                weekday = None
            if val and (weekday is None or weekday < 5):
                present_days += 1
                if weekday is not None and weekday < 5:
                    present_weekdays += 1
            c = ws.cell(row=row_idx, column=d+1, value=val)
            c.border = border
            c.alignment = center
            # highlight weekend cells slightly
            try:
                import datetime
                weekday = datetime.date(year, month, d).weekday()
                if weekday >= 5:
                    c.fill = weekend_fill
            except Exception:
                pass

        # calculate and write presence percentage in the final column
        try:
            # compute percentage relative to total weekdays only
            if total_weekdays > 0:
                percent = (present_weekdays / total_weekdays) * 100
            else:
                percent = 0
            percent_str = f"{percent:.1f}%"
        except Exception:
            percent_str = ''
        pc = ws.cell(row=row_idx, column=last_day+2, value=percent_str)
        pc.border = border
        pc.alignment = center
        row_idx += 1

    # autosize columns a bit (use column indices to avoid MergedCell issues)
    from openpyxl.utils import get_column_letter as _get_col
    for col_idx in range(1, ws.max_column + 1):
        col_letter = _get_col(col_idx)
        max_length = 0
        for cell in ws[col_letter]:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except Exception:
                pass
        adjusted = (max_length + 2)
        ws.column_dimensions[col_letter].width = adjusted

    # save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    filename = f"attendance_{year}_{month}.xlsx"
    response = HttpResponse(output.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename={filename}'
    return response


export_month_pivot_xlsx.short_description = "Export selected month attendance (XLSX styled)"

@admin.register(StudentInfo)
class PatientAdmin(admin.ModelAdmin):
    actions = [export_as_csv, export_month_pivot_xlsx]
    ordering = ['date_time']

admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'date_joined']
    actions = [export_as_csv]
    ordering = ['date_joined']

