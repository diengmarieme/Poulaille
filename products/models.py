from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    """Catégories de produits"""
    
    name = models.CharField('Nom', max_length=100)
    slug = models.SlugField('Slug', unique=True, blank=True)
    description = models.TextField('Description', blank=True)
    image = models.ImageField('Image', upload_to='categories/', blank=True, null=True)
    order = models.IntegerField('Ordre', default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    """Produits"""
    
    UNIT_CHOICES = [
        ('piece', 'Pièce'),
        ('plateau', 'Plateau'),
        ('kg', 'Kilogramme'),
        ('carton', 'Carton'),
        ('sac', 'Sac'),
    ]
    
    name = models.CharField('Nom', max_length=200)
    slug = models.SlugField('Slug', unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    description = models.TextField('Description')
    price = models.DecimalField('Prix (FCFA)', max_digits=10, decimal_places=0)
    unit = models.CharField('Unité', max_length=20, choices=UNIT_CHOICES, default='piece')
    stock = models.IntegerField('Stock', default=0)
    image_main = models.ImageField('Image principale', upload_to='products/')
    is_available = models.BooleanField('Disponible', default=True)
    is_featured = models.BooleanField('Produit phare', default=False)
    views_count = models.IntegerField('Vues', default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Produit'
        verbose_name_plural = 'Produits'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.price} FCFA"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def get_final_price(self):
        return self.price


class ProductImage(models.Model):
    """Images supplémentaires"""
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField('Image', upload_to='products/gallery/')
    order = models.IntegerField('Ordre', default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Image produit'
        verbose_name_plural = 'Images produits'
        ordering = ['order']
    
    def __str__(self):
        return f"Image {self.order} - {self.product.name}"


class Promotion(models.Model):
    """Promotions sur les produits"""
    
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='promotion')
    discount_percentage = models.IntegerField('Réduction (%)')
    start_date = models.DateTimeField('Date début')
    end_date = models.DateTimeField('Date fin')
    is_active = models.BooleanField('Active', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Promotion'
        verbose_name_plural = 'Promotions'
    
    def __str__(self):
        return f"{self.product.name} - {self.discount_percentage}%"