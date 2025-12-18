from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, LoginForm, AddressForm
from .models import Address
import random

def register_view(request):
    """Vue d'inscription"""
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            
            # Générer code de vérification
            user.verification_code = str(random.randint(100000, 999999))
            user.save()
            
            # TODO: Envoyer SMS avec le code (à implémenter plus tard)
            # send_verification_sms(user.phone, user.verification_code)
            
            messages.success(request, 'Inscription réussie ! Vérifiez votre téléphone pour le code de vérification.')
            return redirect('verify_account', user_id=user.id)
    else:
        form = RegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Vue de connexion"""
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {user.username} !')
                
                # Rediriger selon le type d'utilisateur
                if user.user_type == 'livreur':
                    return redirect('livreur_dashboard')
                elif user.user_type == 'admin':
                    return redirect('admin:index')
                else:
                    return redirect('home')
        else:
            messages.error(request, 'Email/téléphone ou mot de passe incorrect.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Vue de déconnexion"""
    logout(request)
    messages.info(request, 'Vous êtes déconnecté.')
    return redirect('home')


def verify_account(request, user_id):
    """Vue de vérification du compte"""
    # TODO: Implémenter la vérification
    messages.info(request, 'Vérification du compte à implémenter.')
    return redirect('login')


@login_required
def profile_view(request):
    """Vue du profil utilisateur"""
    addresses = request.user.addresses.all()
    
    context = {
        'user': request.user,
        'addresses': addresses
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def add_address(request):
    """Ajouter une adresse"""
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, 'Adresse ajoutée avec succès !')
            return redirect('profile')
    else:
        form = AddressForm()
    
    return render(request, 'accounts/add_address.html', {'form': form})


@login_required
def edit_address(request, address_id):
    """Modifier une adresse"""
    address = get_object_or_404(Address, id=address_id, user=request.user)
    
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, 'Adresse modifiée avec succès !')
            return redirect('profile')
    else:
        form = AddressForm(instance=address)
    
    return render(request, 'accounts/edit_address.html', {'form': form, 'address': address})


@login_required
def delete_address(request, address_id):
    """Supprimer une adresse"""
    address = get_object_or_404(Address, id=address_id, user=request.user)
    address.delete()
    messages.success(request, 'Adresse supprimée.')
    return redirect('profile')
