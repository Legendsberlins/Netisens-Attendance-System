from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StudentInfo
import uuid
from django.utils.text import slugify
from validator_collection import checkers
from django.utils.dateparse import parse_date
from datetime import datetime

@login_required
def index(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        age = request.POST.get('age')
        date_time = request.POST.get('date_time')
        address = request.POST.get('address')
        referral = request.POST.get('referral')
        course_registered = request.POST.get('course_registered')

        # Save to database - create a new record for every submission so the same
        # email can have multiple entries (e.g., visit records across dates).
        StudentInfo.objects.create(
            email=email,
            first_name=first_name,
            last_name=last_name,
            age=age,
            date_time=date_time,
            address=address,
            referral=referral,
            course_registered=course_registered
        )

        messages.success(request, "Student registered successfully!")
        return redirect('index')

    return render(request, 'forms/form.html')
    

def login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        if email == 'admin@netisensict.com':
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                user = User.objects.create_user(
                    username='tech_admin',
                    email=email,
                    password='netisensict2025%',
                    first_name='Tech',
                    last_name='Admin'
                )
                staff_group = Group.objects.get_or_create(name='Admin')[0]
                user.groups.add(staff_group)

            user = authenticate(username=user.username, password=password)

            if user is not None:
                auth_login(request, user)
                return redirect('index')
            else:
                messages.info(request, 'Incorrect password.')
                return redirect('login')
        else:
            messages.info(request, 'Access denied.')
            return redirect('login')
    return render(request, 'forms/login.html')


@login_required
def logout(request):
    if request.user.is_authenticated:
        request.session.flush()
    return redirect('login')


@login_required
def database(request):
    date_query = request.GET.get('date')
    if date_query:
        date = parse_date(date_query)
        start = datetime.combine(date, datetime.min.time())
        end = datetime.combine(date, datetime.max.time())
        student_database = StudentInfo.objects.filter(date_time__range=(start, end)).order_by('date_time')
    else:
        student_database = []
    return render(
        request,
        'forms/database.html',
        {'student_database_html': student_database, 'date_query_html': date_query}
    )