from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from .models import Delivery
from orders.models import Order, OrderStatusHistory
from datetime import datetime

@login_required
def livreur_dashboard(request):
    """Dashboard du livreur"""
    
    # Vérifier que c'est un livreur
    if request.user.user_type != 'livreur':
        messages.error(request, 'Accès non autorisé.')
        return redirect('home')
    
    # Livraisons assignées (en attente d'acceptation)
    deliveries_assigned = Delivery.objects.filter(
        livreur=request.user,
        status='assigne'
    )
    
    # Livraisons en cours
    deliveries_in_progress = Delivery.objects.filter(
        livreur=request.user,
        status__in=['acceptee', 'en_cours']
    )
    
    # Statistiques
    today = datetime.now().date()
    today_deliveries = Delivery.objects.filter(
        livreur=request.user,
        delivered_at__date=today
    ).count()
    
    total_deliveries = Delivery.objects.filter(
        livreur=request.user,
        status='terminee'
    ).count()
    
    context = {
        'deliveries_assigned': deliveries_assigned,
        'deliveries_in_progress': deliveries_in_progress,
        'today_deliveries': today_deliveries,
        'total_deliveries': total_deliveries
    }
    return render(request, 'delivery/livreur_dashboard.html', context)


@login_required
def delivery_detail(request, delivery_id):
    """Détail d'une livraison"""
    delivery = get_object_or_404(Delivery, id=delivery_id, livreur=request.user)
    
    context = {
        'delivery': delivery
    }
    return render(request, 'delivery/delivery_detail.html', context)


@login_required
def accept_delivery(request, delivery_id):
    """Accepter une livraison"""
    delivery = get_object_or_404(Delivery, id=delivery_id, livreur=request.user)
    
    if delivery.status == 'assigne':
        delivery.status = 'acceptee'
        delivery.accepted_at = timezone.now()
        delivery.save()
        
        # Mettre à jour le statut de la commande
        delivery.order.status = 'en_preparation'
        delivery.order.save()
        
        # Historique
        OrderStatusHistory.objects.create(
            order=delivery.order,
            status='en_preparation',
            changed_by=request.user,
            notes='Livraison acceptée par le livreur'
        )
        
        messages.success(request, 'Livraison acceptée !')
    else:
        messages.error(request, 'Cette livraison ne peut pas être acceptée.')
    
    return redirect('livreur_dashboard')


@login_required
def refuse_delivery(request, delivery_id):
    """Refuser une livraison"""
    delivery = get_object_or_404(Delivery, id=delivery_id, livreur=request.user)
    
    if delivery.status == 'assigne':
        delivery.status = 'refusee'
        delivery.save()
        
        # TODO: Réassigner à un autre livreur
        
        messages.info(request, 'Livraison refusée.')
    
    return redirect('livreur_dashboard')


@login_required
def start_delivery(request, delivery_id):
    """Commencer la livraison"""
    delivery = get_object_or_404(Delivery, id=delivery_id, livreur=request.user)
    
    if delivery.status == 'acceptee':
        delivery.status = 'en_cours'
        delivery.started_at = timezone.now()
        delivery.save()
        
        delivery.order.status = 'en_livraison'
        delivery.order.save()
        
        OrderStatusHistory.objects.create(
            order=delivery.order,
            status='en_livraison',
            changed_by=request.user,
            notes='Livraison en cours'
        )
        
        messages.success(request, 'Livraison démarrée !')
    
    return redirect('delivery_detail', delivery_id=delivery_id)


@login_required
def complete_delivery(request, delivery_id):
    """Marquer la livraison comme terminée"""
    delivery = get_object_or_404(Delivery, id=delivery_id, livreur=request.user)
    
    if request.method == 'POST':
        if delivery.status == 'en_cours':
            delivery.status = 'terminee'
            delivery.delivered_at = timezone.now()
            
            # Si paiement en espèces, confirmer le paiement
            if delivery.order.payment_method == 'cash':
                payment_confirmed = request.POST.get('payment_confirmed') == 'on'
                delivery.payment_confirmed = payment_confirmed
                
                if payment_confirmed:
                    delivery.order.payment_status = True
                    delivery.order.payment_date = timezone.now()
            
            delivery.livreur_notes = request.POST.get('notes', '')
            delivery.save()
            
            delivery.order.status = 'livree'
            delivery.order.save()
            
            OrderStatusHistory.objects.create(
                order=delivery.order,
                status='livree',
                changed_by=request.user,
                notes='Livraison terminée'
            )
            
            messages.success(request, 'Livraison terminée avec succès !')
            return redirect('livreur_dashboard')
    
    return render(request, 'delivery/complete_delivery.html', {'delivery': delivery})


@login_required
def toggle_availability(request):
    """Activer/désactiver la disponibilité du livreur"""
    if request.user.user_type == 'livreur':
        request.user.is_available = not request.user.is_available
        request.user.save()
        
        status = 'disponible' if request.user.is_available else 'indisponible'
        messages.success(request, f'Vous êtes maintenant {status}.')
    
    return redirect('livreur_dashboard')