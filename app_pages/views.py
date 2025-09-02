from django.db import transaction
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.forms import UserCreationForm
from .forms import UserRegistrationForm, UserProfileForm
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from app_album_viewer.models import UserProfile, Comment

# Function to display the home page


def show_home(request):
    """Renders and returns the home template"""
    return HttpResponse(render(request, 'home.html'))

# Function to display the help page


def show_help(request):
    """Renders and returns the help template"""
    return HttpResponse(render(request, 'help.html'))

# Function to display the about page


def show_about(request):
    """Renders and returns the about template"""
    return HttpResponse(render(request, 'about.html'))

# Function to display the contact page


def show_contact(request):
    """Renders and returns the contact template"""
    return HttpResponse(render(request, 'contact.html'))

# Function to handle user registration


def registerUser(request):
    """Handles user registration form submission and saves user and profile information"""
    if request.method == "POST":
        form = UserRegistrationForm(request.POST or None)
        form2 = UserProfileForm(request.POST or None)
        if form.is_valid() and form2.is_valid():
            # Use atomic transaction to ensure data consistency
            with transaction.atomic():
                user = form.save()
                profile = form2.save(commit=False)
                profile.user = user
                profile.save()
            messages.success(
                request, 'Registration successful. You can now log in.')
            return redirect('login')
        else:
            messages.error(request, f'Some info were not valid, try again')
            # Loop through errors in both forms and add messages
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'Error in {field}: {error}')
            for field, errors in form2.errors.items():
                for error in errors:
                    messages.error(request, f'Error in {field}: {error}')
            return redirect('signup')
    else:
        # Render signup form if request is not POST
        form = UserRegistrationForm()
        form2 = UserProfileForm()
        context = {'form': form, 'form2': form2}
        return render(request, 'registration/signup.html', context)

# Function to display user account details


def show_account(request):
    """Displays user account details and associated comments"""
    if request.user.is_superuser:
        # Superusers cannot access this view
        messages.error(
            request, f'Please use a normal user account to use this view.')
        return redirect('show_home')
    user = request.user
    if request.user.is_anonymous:
        # Anonymous users cannot access this view
        messages.error(request, f'Log in to view your account')
        return redirect('login')
    profile = get_object_or_404(UserProfile, user_id=user.id)
    comments = Comment.objects.filter(Commenter=profile.display_name)
    context = {'profile': profile, 'comments': comments}
    return render(request, 'accountView.html', context)
