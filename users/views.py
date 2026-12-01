
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import UserDetailsForm, ProfileForm
from .models import UserProfile
from django.contrib import messages
from django.contrib import messages
from .forms import UserDetailsForm, ProfileForm
from .models import UserProfile
# REGISTER
def register_view(request):

    if request.method == "POST":

        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")

    else:
        form = UserCreationForm()

    return render(
        request,
        "register.html",
        {"form": form}
    )


# LOGIN
def login_view(request):

    # Already logged-in user
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()
            login(request, user)

            # Open actual resume dashboard
            return redirect("dashboard")

    else:
        form = AuthenticationForm()

    return render(
        request,
        "login.html",
        {"form": form}
    )


# LOGOUT
def logout_view(request):

    logout(request)

    # After logout, open Home page
    return redirect("home")





@login_required

# EDIT AND VIEW PROFILE
@login_required
def edit_profile(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    editing = request.GET.get('edit') == '1'

    if request.method == "POST":

        user_form = UserDetailsForm(
            request.POST,
            instance=request.user
        )

        profile_form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            user_form.save()
            profile_form.save()

            messages.success(
                request,
                "Profile updated successfully!"
            )

            return redirect('edit_profile')

        editing = True

    elif editing:

        user_form = UserDetailsForm(
            instance=request.user
        )

        profile_form = ProfileForm(
            instance=profile
        )

    else:
        user_form = None
        profile_form = None

    return render(
        request,
        'profile.html',
        {
            'profile': profile,
            'user_form': user_form,
            'profile_form': profile_form,
            'editing': editing
        }
    )

# OLD DASHBOARD URL
@login_required
def analysis_dashboard(request):

    # Redirect to actual resume dashboard
    return redirect("dashboard")
