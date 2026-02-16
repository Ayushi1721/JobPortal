from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required

from jobs.models import Job, JobApplication


# ---------- HOME ----------
def home(request):
    return render(request, 'home.html')


# ---------- PUBLIC JOB INFO PAGE ----------
# Navbar "Jobs" ke liye
def jobs(request):
    return render(request, 'jobs.html')


# ---------- REAL JOB LIST (LOGIN REQUIRED) ----------
@login_required
def view_jobs(request):
    all_jobs = Job.objects.all()
    return render(request, 'view_jobs.html', {'jobs': all_jobs})


# ---------- APPLY JOB ----------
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
            resume=request.FILES.get('resume')
        )
        return redirect('/applications/')

    return render(request, 'apply.html', {'job': job})


# ---------- LOGIN ----------
def login(request):
    error = ""

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(username=email)
        except User.DoesNotExist:
            user_obj = None

        if user_obj:
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
            if user:
                auth_login(request, user)
                return redirect('/dashboard/')
            else:
                error = "Wrong password"
        else:
            error = "User not registered"

    return render(request, 'login.html', {'error': error})


# ---------- LOGOUT ----------
def logout(request):
    auth_logout(request)
    return redirect('/login/')


# ---------- REGISTER ----------
def register(request):
    error = ""

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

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
            return redirect('/dashboard/')

    return render(request, 'register.html', {'error': error})


# ---------- DASHBOARD ----------
@login_required
def dashboard(request):
    return render(request, 'dashboard.html')


# ---------- MY APPLICATIONS ----------
@login_required
def applications(request):
    apps = JobApplication.objects.filter(user=request.user)
    return render(request, 'applications.html', {'apps': apps})


# ---------- PROFILE ----------
@login_required
def profile(request):
    if request.method == "POST":
        request.user.first_name = request.POST.get("name")
        request.user.save()
        return redirect('/dashboard/')

    return render(request, 'profile.html')
