from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password
from .models import CustomUser, Complaint
from django.contrib.auth.decorators import login_required

# Home page
def home_view(request):
    return render(request, 'municipalityapp/home.html')

# Register (User only)
def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if not CustomUser.objects.filter(username=username).exists():
            CustomUser.objects.create(username=username, password=make_password(password), role='User')
            messages.success(request, 'User registered successfully')
            return redirect('municipalityapp:login')
        else:
            messages.error(request, 'Username already exists')
    return render(request, 'municipalityapp/register.html')

# Login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('municipalityapp:dashboard')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'municipalityapp/login.html')

# Logout
def logout_view(request):
    logout(request)
    return redirect('municipalityapp:login')

# Dashboard
def dashboard_view(request):
    if request.user.role == 'User':
        complaints = Complaint.objects.filter(user=request.user)
    elif request.user.role == 'Worker':
        complaints = Complaint.objects.filter(assigned_worker=request.user)
    elif request.user.role == 'Admin':          # <-- inga
        complaints = Complaint.objects.all()   # <-- inga
    else:
        complaints = Complaint.objects.none()

    return render(request, 'municipalityapp/dashboard.html', {'complaints': complaints})


# Create complaint (User)
def complaint_create_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        Complaint.objects.create(user=request.user, title=title, description=description, image=image)
        messages.success(request, 'Complaint submitted')
        return redirect('municipalityapp:dashboard')
    return render(request, 'municipalityapp/complaint_create.html')

# Assign complaint to worker (Admin)
def assign_worker_view(request, complaint_id):
    # Get the complaint object
    complaint = get_object_or_404(Complaint, id=complaint_id)

    # ✅ Correct user area reference
    user_area = complaint.user.area  

    # Get workers in the same area
    workers = CustomUser.objects.filter(role='Worker', area=user_area)


    print(f"Complaint user area: {complaint.user.area}")  # Debug
    print(f"Workers queryset: {workers}")  # Debug

    if request.method == 'POST':
        # Get selected worker and admin message from form
        worker_id = request.POST.get('worker')
        message = request.POST.get('admin_message')

        # Fetch the worker object
        worker = get_object_or_404(CustomUser, id=worker_id, role='Worker')

        # Assign worker and message
        complaint.assigned_worker = worker
        complaint.admin_message = message
        complaint.status = 'Assigned to Worker'
        complaint.save()

        messages.success(request, f'Worker {worker.username} assigned successfully!')
        return redirect('municipalityapp:dashboard')

    # Render the assign worker template
    return render(request, 'municipalityapp/assign_worker.html', {'complaint': complaint, 'workers': workers})


@login_required
def worker_dashboard_view(request):
    if request.user.role != 'Worker':
        return redirect('municipalityapp:login')  # Non-worker cannot access

    complaints = Complaint.objects.filter(assigned_worker=request.user)
    return render(request, 'municipalityapp/worker_dashboard.html', {'complaints': complaints})



@login_required
def worker_submit_complaint_view(request):
    if request.user.role != 'Worker':
        return redirect('municipalityapp:login')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        complaint = Complaint.objects.create(
            user=request.user,  # worker themselves submitting
            title=title,
            description=description,
            image=image,
            status='Pending'
        )

        messages.success(request, 'Complaint submitted successfully!')
        return redirect('municipalityapp:worker_dashboard')

    return render(request, 'municipalityapp/worker_submit_complaint.html')






@login_required
def worker_finish_view(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    if request.user.role != 'Worker' or request.user != complaint.assigned_worker:
        messages.error(request, "You are not authorized to update this complaint.")
        return redirect('worker_dashboard')

    if request.method == 'POST':
        finished_image = request.FILES.get('finished_image')
        complaint.finished_image = finished_image
        complaint.status = 'Finished'
        complaint.save()
        messages.success(request, "Work submitted successfully!")
        return redirect('worker_dashboard')

    return render(request, 'municipalityapp/worker_finish.html')



@login_required
def admin_dashboard_view(request):
    # Only admin can access
    if request.user.role != 'Admin':
        return redirect('municipalityapp:login')

    # Get all complaints
    complaints = Complaint.objects.all().order_by('-created_at')

    return render(request, 'municipalityapp/admin_dashboard.html', {
        'complaints': complaints
    })