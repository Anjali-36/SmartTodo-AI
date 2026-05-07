from django.shortcuts import render, redirect
from .forms import CustomRegistrationForm
from django.contrib import messages

def register(request):
    if request.method == "POST":
        register_form = CustomRegistrationForm(request.POST)
        if register_form.is_valid():
            register_form.save()
            messages.success(request, "Registration successful! You can now log in.")
            return redirect("Todolist")
    else:
        register_form = CustomRegistrationForm()
    return render(request, "register.html", {"register_form": register_form})
