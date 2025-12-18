from django.db import models
from django.conf import settings
from products.models import Product
from accounts1.models import Address  # ← CORRECTION ICI
from datetime import datetime

class Cart(models.Model):
    """Panier d'achat"""
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField('Date création', auto_now_add=True)
    updated_at = models.DateTimeField('Dernière mise à jour', auto_now=True)
    
    class Meta:
        verbose_name = 'Panier'
        verbose_name_plural = 'Paniers'
    
    def __str__(self):
        return f"Panier de {self.user.username}"
    
    def get_total(self):
        """Calcule le total du panier"""
        return sum(item.get_subtotal() for item in self.items.all())
    
    def get_items_count(self):
        """Retourne le nombre d'articles"""
        return self.items.count()


class CartItem(models.Model):
    """Articles dans le panier"""
    
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField('Quantité', default=1)
    added_at = models.DateTimeField('Date ajout', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Article panier'
        verbose_name_plural = 'Articles panier'
        unique_together = ['cart', 'product']
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
    def get_subtotal(self):
        """Calcule le sous-total de l'article"""
        return self.product.get_final_price() * self.quantity


class Order(models.Model):
    """Commandes"""
    
    STATUS_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('en_preparation', 'En préparation'),
        ('en_livraison', 'En livraison'),
        ('livree', 'Livrée'),
        ('annulee', 'Annulée'),
    ]
    
    PAYMENT_CHOICES = [
        ('wave', 'Wave'),
        ('orange_money', 'Orange Money'),
        ('free_money', 'Free Money'),
        ('cash', 'Espèces à la livraison'),
    ]
    
    # Info commande
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField('Numéro commande', max_length=20, unique=True)
    
    # Adresse de livraison
    delivery_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True)
    delivery_address_text = models.TextField('Adresse livraison')
    delivery_phone = models.CharField('Téléphone livraison', max_length=15)
    
    # Montants
    subtotal = models.DecimalField('Sous-total', max_digits=10, decimal_places=0)
    delivery_fee = models.DecimalField('Frais de livraison', max_digits=10, decimal_places=0)
    total_amount = models.DecimalField('Montant total', max_digits=10, decimal_places=0)
    
    # Paiement
    payment_method = models.CharField('Méthode de paiement', max_length=20, choices=PAYMENT_CHOICES)
    payment_status = models.BooleanField('Paiement effectué', default=False)
    payment_date = models.DateTimeField('Date paiement', null=True, blank=True)
    transaction_id = models.CharField('ID Transaction', max_length=100, blank=True)
    
    # Statut
    status = models.CharField('Statut', max_length=20, choices=STATUS_CHOICES, default='en_attente')
    
    # Autres
    notes = models.TextField('Notes', blank=True)
    created_at = models.DateTimeField('Date création', auto_now_add=True)
    updated_at = models.DateTimeField('Dernière modification', auto_now=True)
    
    class Meta:
        verbose_name = 'Commande'
        verbose_name_plural = 'Commandes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Commande {self.order_number}"
    
    @staticmethod
    def generate_order_number():
        """Génère un numéro de commande unique"""
        date_str = datetime.now().strftime('%Y%m%d')
        count = Order.objects.filter(created_at__date=datetime.now().date()).count() + 1
        return f'CMD-{date_str}-{count:04d}'


class OrderItem(models.Model):
    """Articles de la commande"""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    product_name = models.CharField('Nom produit', max_length=200)
    product_price = models.DecimalField('Prix unitaire', max_digits=10, decimal_places=0)
    quantity = models.IntegerField('Quantité')
    
    class Meta:
        verbose_name = 'Article commande'
        verbose_name_plural = 'Articles commande'
    
    def __str__(self):
        return f"{self.quantity} x {self.product_name}"
    
    def get_subtotal(self):
        """Calcule le sous-total"""
        return self.product_price * self.quantity


class OrderStatusHistory(models.Model):
    """Historique des changements de statut"""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField('Statut', max_length=20)
    changed_at = models.DateTimeField('Date changement', auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    notes = models.TextField('Notes', blank=True)
    
    class Meta:
        verbose_name = 'Historique statut'
        verbose_name_plural = 'Historiques statuts'
        ordering = ['-changed_at']
    
    def __str__(self):
        return f"{self.order.order_number} - {self.status}"