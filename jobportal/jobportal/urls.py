from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.conf.urls.static import static

from jobs.models import Job, JobApplication


# ---------- VIEWS ----------

def home(request):
    return render(request, 'home.html')


# Public Jobs Info Page
def jobs(request):
    return render(request, 'jobs.html')


# Real Jobs Page (Login Required)
@login_required
def view_jobs(request):
    all_jobs = Job.objects.all()
    return render(request, 'view_jobs.html', {'jobs': all_jobs})


# Apply Job
@login_required
def apply(request):
    job_id = request.GET.get('job_id')
    job = get_object_or_404(Job, id=job_id)

    if request.method == "POST":
        JobApplication.objects.create(
            user=request.user,
            job=job,
            full_name=request.user.first_name,
            email=request.user.email,
            resume=request.FILES.get('resume'),
            status="Pending"
        )
        return redirect('dashboard')

    return render(request, 'apply.html', {'job': job})


# Login
def login(request):
    error = ""

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)

        if user:
            auth_login(request, user)

            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)

            return redirect('dashboard')
        else:
            error = "Invalid email or password"

    return render(request, 'login.html', {'error': error})


# Logout
def user_logout(request):
    auth_logout(request)
    return redirect('login')


# Register
def register(request):
    error = ""

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            error = "Passwords do not match"

        elif User.objects.filter(username=email).exists():
            error = "Email already registered"

        else:
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=name
            )
            auth_login(request, user)

            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)

            return redirect('dashboard')

    return render(request, 'register.html', {'error': error})


@login_required
def dashboard(request):
    return render(request, 'dashboard.html')


@login_required
def applications(request):
    apps = JobApplication.objects.filter(user=request.user)
    return render(request, 'applications.html', {'apps': apps})


@login_required
def profile(request):
    return render(request, 'profile.html')


# ---------- URL PATTERNS ----------

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', home, name='home'),
    path('jobs/', jobs, name='jobs'),                 # Public jobs page
    path('view-jobs/', view_jobs, name='view_jobs'),  # Real jobs page
    path('apply/', apply, name='apply'),
    path('login/', login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('register/', register, name='register'),
    path('dashboard/', dashboard, name='dashboard'),
    path('applications/', applications, name='applications'),
    path('profile/', profile, name='profile'),
]


# MEDIA FILES
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
