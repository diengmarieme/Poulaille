from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """Modèle utilisateur personnalisé"""
    
    USER_TYPES = [
        ('client', 'Client'),
        ('restaurant', 'Restaurant'),
        ('hotel', 'Hôtel'),
        ('livreur', 'Livreur'),
        ('admin', 'Administrateur'),
    ]
    
    user_type = models.CharField('Type utilisateur', max_length=20, choices=USER_TYPES, default='client')
    phone = models.CharField('Téléphone', max_length=15, unique=True)
    address = models.TextField('Adresse', blank=True)
    is_verified = models.BooleanField('Compte vérifié', default=False)
    verification_code = models.CharField('Code de vérification', max_length=6, blank=True)
    
    # Pour restaurants/hôtels
    company_name = models.CharField('Nom entreprise', max_length=200, blank=True)
    ninea = models.CharField('Numéro NINEA', max_length=50, blank=True)
    
    # Pour livreurs
    vehicle_type = models.CharField('Type de véhicule', max_length=50, blank=True)
    is_available = models.BooleanField('Disponible', default=True)
    
    created_at = models.DateTimeField('Date création', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


class Address(models.Model):
    """Adresses de livraison"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField('Libellé', max_length=50)
    full_address = models.TextField('Adresse complète')
    city = models.CharField('Ville', max_length=100, default='Dakar')
    phone = models.CharField('Téléphone', max_length=15)
    is_default = models.BooleanField('Adresse par défaut', default=False)
    created_at = models.DateTimeField('Date création', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Adresse'
        verbose_name_plural = 'Adresses'
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.label} - {self.user.username}"
    
    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)