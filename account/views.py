from django.shortcuts import render, redirect
from .models import Account
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse

# Registration view
def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        roll = request.POST.get('roll')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm')

        if password != confirm:
            return render(request, 'register.html', {'msg': 'Passwords do not match'})

        if Account.objects.filter(email=email).exists():
            return render(request, 'register.html', {'msg': 'Email already registered'})

        if Account.objects.filter(rollno=roll).exists():
            return render(request, 'register.html', {'msg': 'Roll number already registered'})

        hashed_password = make_password(password)

        user = Account(name=name, rollno=roll, email=email, password=hashed_password)
        user.save()

        # Send verification email
        verification_link = request.build_absolute_uri(
            reverse('verify_email', kwargs={'token': str(user.verification_token)})
        )
        send_mail(
            'Verify Your Email - JIT College',
            f'Hi {user.name},\n\nClick the link to verify your email: {verification_link}',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )

        return render(request, 'register.html', {'msg': 'Registration successful! Check your email to verify your account.'})

    return render(request, 'register.html')


# Email verification view
from django.contrib import messages
from django.shortcuts import redirect

def verify_email(request, token):
    user = Account.objects.filter(verification_token=token).first()
    if user:
        user.is_verified = True
        user.save()

        # Add a success message
        messages.success(request, 'Email verified! You can now log in.')

        # Redirect to login page
        return redirect('login')
    else:
        messages.error(request, 'Invalid verification link')
        return redirect('login')



# Login view
def login_view(request):
    if request.method == 'POST':
        roll = request.POST.get('roll')
        password = request.POST.get('password')

        user = Account.objects.filter(rollno=roll).first()

        if user:
            if not user.is_verified:
                return render(request, 'login.html', {'msg': 'Email not verified. Please check your email.'})

            if check_password(password, user.password):
                request.session['user_id'] = user.id
                request.session['user_name'] = user.name
                return redirect('grievance')

        return render(request, 'login.html', {'msg': 'Invalid roll number or password'})

    return render(request, 'login.html')


# Logout view
def logout_view(request):
    request.session.flush()
    return redirect('index')


from django.contrib.auth.hashers import make_password

def update_profile(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = Account.objects.get(id=request.session['user_id'])

    if request.method == 'POST':
        name = request.POST.get('name')
        rollno = request.POST.get('roll')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm')

        # Password check
        if password:
            if password != confirm:
                return render(request, 'update_profile.html', {'user': user, 'msg': 'Passwords do not match'})
            user.password = make_password(password)

        # Roll/email uniqueness check
        if Account.objects.exclude(id=user.id).filter(rollno=rollno).exists():
            return render(request, 'update_profile.html', {'user': user, 'msg': 'Roll number already exists'})
        if Account.objects.exclude(id=user.id).filter(email=email).exists():
            return render(request, 'update_profile.html', {'user': user, 'msg': 'Email already exists'})

        # Update fields
        user.name = name
        user.rollno = rollno
        user.email = email
        user.save()

        # Update session
        request.session['user_name'] = user.name

        return render(request, 'update_profile.html', {'user': user, 'msg': 'Profile updated successfully!'})

    return render(request, 'update_profile.html', {'user': user})


from django.shortcuts import render, redirect
from .models import Account

def profile_view(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = Account.objects.get(id=request.session['user_id'])
    return render(request, 'profile.html', {'user': user})
