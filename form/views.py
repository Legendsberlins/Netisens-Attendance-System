from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import PatientInfo
import uuid
from django.utils.text import slugify
from validator_collection import checkers
from django.utils.dateparse import parse_date
from datetime import datetime, timedelta

@login_required
def index(request):
    if request.method == 'POST':
        email = request.POST['email']
        first_name = request.POST['first_name'].capitalize()
        last_name = request.POST['last_name'].capitalize()
        date_time = request.POST['date_time']
        referral = request.POST['referral']
        address = request.POST['address']
        pharmacy = request.POST.get('pharmacy_name', '').capitalize()
        age = int(request.POST['age'])

        if checkers.is_email(email):
            allowed_tlds = ['com', 'org', 'net', 'edu']
            domain = email.split('.')[-1]
            if domain in allowed_tlds:
                base_username = slugify(email.split('@')[0])
                unique_username = f"{base_username}-{uuid.uuid4().hex[:6]}"

                user = User.objects.create_user(email = email, first_name = first_name, last_name = last_name, username = unique_username)

                PatientInfo.objects.create(
                    user=user,
                    first_name = user.first_name,
                    last_name = user.last_name,
                    date_time=date_time,
                    referral=referral,
                    address=address,
                    pharmacy=pharmacy,
                    age = age
                )
                return redirect('index')
            else:
                messages.info(request, 'Invalid Domain Name')
                return redirect('index')
        else:
            messages.info(request, 'Invalid email')
            return redirect('index')

    else:
        return render(request, 'forms/form.html')
    
def login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        if email == 'gatewayhospital@gmail.com':
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
            
                user = User.objects.create_user(
                    username='gateway_staff',
                    email=email,
                    password='Getaway200%',
                    first_name='Gateway',
                    last_name='Hospital'
                )
                staff_group = Group.objects.get_or_create(name='Staff')[0]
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
        patient_database = PatientInfo.objects.filter(date_time__range=(start,end)).order_by('date_time')
    else:
        patient_database = []
    return render(request, 'forms/database.html', {'patient_database_html': patient_database, 'date_query_html': date_query})
