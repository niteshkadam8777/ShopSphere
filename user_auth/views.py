from django.shortcuts import redirect, render
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from base.views import *
from base.views import cart_count

def login_(request):

    if request.method == 'POST':
        username=request.POST['username']
        password=request.POST['password']
        u=authenticate(username=username,password=password)
        if u:
            login(request,u)
            return redirect('home')

        # logic for wrong credentials
       

    return render(request,'login_.html',{'login_':True})

def register(request):
    if request.method == 'POST':
        first_name=request.POST['first_name']
        last_name=request.POST['last_name']
        email=request.POST['email']
        username=request.POST['username']
        password=request.POST['password']
        comfirm_password=request.POST['confirm_password']
        # logic for confirm pass,
        # integrity,
        #  password length min 8char max16 and mixchar
        u=User.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            username=username
        )
        u.set_password(password)
        u.save()
        return redirect('login_')
    return render(request,'register.html',{'login_':True})


def logout_(request):
    logout(request)
    return redirect('login_')

def profile(request):
    def profile(request):
        if request.method == 'POST':
            # --- 1. Handle Update Profile Form Submission ---
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            email = request.POST.get('email')
            
            # Get the current user object
            user = request.user
            
            # Update fields if they were submitted and are not empty
            
            if first_name:
                user.first_name = first_name
            if last_name:
                user.last_name = last_name
            if email:
                user.email = email
                
            # Save changes to the database
            user.save()
            
            # Optionally, add a success message here before redirecting
            
            return redirect('profile') # Redirect back to the profile page
            
        # --- 2. Handle GET Request (Display Profile) ---
        # cart_count(request) should be the fixed version that checks request.user.is_authenticated
        # You might need to adjust 'cart_count' import or usage depending on how it's structured.
        return render(request, 'user_auth/profile.html', {
            'profile': True,
            'cart_count': cart_count(request) if request.user.is_authenticated else 0 # Use the safe cart_count
        })

    # write logic for update profile and reset password

    return render(request,'profile.html',{'profile':True,'cart_count':cart_count(request)})
    


