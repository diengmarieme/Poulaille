from django.db import models
from django.conf import settings
from orders.models import Order

class DeliveryZone(models.Model):
    """Zones de livraison"""
    
    name = models.CharField('Nom zone', max_length=100)
    delivery_fee = models.DecimalField('Frais de livraison', max_digits=10, decimal_places=0)
    description = models.TextField('Description', blank=True)
    is_active = models.BooleanField('Active', default=True)
    
    class Meta:
        verbose_name = 'Zone de livraison'
        verbose_name_plural = 'Zones de livraison'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.delivery_fee} FCFA"


class Delivery(models.Model):
    """Livraisons"""
    
    STATUS_CHOICES = [
        ('assigne', 'Assignée'),
        ('acceptee', 'Acceptée par livreur'),
        ('refusee', 'Refusée par livreur'),
        ('en_cours', 'En cours de livraison'),
        ('terminee', 'Terminée'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery')
    livreur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type': 'livreur'},
        related_name='deliveries'
    )
    
    status = models.CharField('Statut', max_length=20, choices=STATUS_CHOICES, default='assigne')
    
    # Dates
    assigned_at = models.DateTimeField('Date assignation', auto_now_add=True)
    accepted_at = models.DateTimeField('Date acceptation', null=True, blank=True)
    started_at = models.DateTimeField('Date début livraison', null=True, blank=True)
    delivered_at = models.DateTimeField('Date livraison', null=True, blank=True)
    
    # Notes
    livreur_notes = models.TextField('Notes livreur', blank=True)
    
    # Paiement espèces
    payment_confirmed = models.BooleanField('Paiement confirmé', default=False, help_text='Si paiement en espèces')
    
    class Meta:
        verbose_name = 'Livraison'
        verbose_name_plural = 'Livraisons'
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"Livraison {self.order.order_number}"