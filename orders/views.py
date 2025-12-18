from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Cart, CartItem, Order, OrderItem, OrderStatusHistory
from products.models import Product
from accounts.models import Address

@login_required
def add_to_cart(request, product_id):
    """Ajouter un produit au panier"""
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    # Vérifier le stock
    if product.stock < quantity:
        messages.error(request, 'Stock insuffisant pour ce produit.')
        return redirect('product_detail', slug=product.slug)
    
    # Obtenir ou créer le panier
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Ajouter ou mettre à jour l'article
    cart_item, item_created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not item_created:
        # L'article existe déjà, augmenter la quantité
        new_quantity = cart_item.quantity + quantity
        if product.stock < new_quantity:
            messages.error(request, 'Stock insuffisant pour cette quantité.')
            return redirect('product_detail', slug=product.slug)
        cart_item.quantity = new_quantity
        cart_item.save()
    
    messages.success(request, f'{product.name} ajouté au panier !')
    return redirect('cart_detail')


@login_required
def cart_detail(request):
    """Afficher le panier"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    context = {
        'cart': cart,
        'items': cart.items.all()
    }
    return render(request, 'orders/cart.html', context)


@login_required
def update_cart_item(request, item_id):
    """Mettre à jour la quantité d'un article"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity <= 0:
        cart_item.delete()
        messages.success(request, 'Article retiré du panier.')
    elif cart_item.product.stock < quantity:
        messages.error(request, 'Stock insuffisant.')
    else:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Quantité mise à jour.')
    
    return redirect('cart_detail')


@login_required
def remove_cart_item(request, item_id):
    """Retirer un article du panier"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, 'Article retiré du panier.')
    return redirect('cart_detail')


@login_required
def clear_cart(request):
    """Vider le panier"""
    cart = get_object_or_404(Cart, user=request.user)
    cart.items.all().delete()
    messages.success(request, 'Panier vidé.')
    return redirect('cart_detail')


@login_required
def checkout(request):
    """Page de commande"""
    cart = get_object_or_404(Cart, user=request.user)
    
    if cart.items.count() == 0:
        messages.warning(request, 'Votre panier est vide.')
        return redirect('product_list')
    
    addresses = request.user.addresses.all()
    
    if request.method == 'POST':
        # Récupérer les données du formulaire
        address_id = request.POST.get('address_id')
        payment_method = request.POST.get('payment_method')
        notes = request.POST.get('notes', '')
        
        # Validation
        if not address_id or not payment_method:
            messages.error(request, 'Veuillez remplir tous les champs obligatoires.')
            return redirect('checkout')
        
        address = get_object_or_404(Address, id=address_id, user=request.user)
        
        # Vérifier les stocks
        for item in cart.items.all():
            if item.product.stock < item.quantity:
                messages.error(request, f'Stock insuffisant pour {item.product.name}.')
                return redirect('cart_detail')
        
        # Créer la commande
        order = Order.objects.create(
            user=request.user,
            order_number=Order.generate_order_number(),
            delivery_address=address,
            delivery_address_text=f"{address.full_address}, {address.city}",
            delivery_phone=address.phone,
            subtotal=cart.get_total(),
            delivery_fee=2000,  # À calculer selon la zone
            total_amount=cart.get_total() + 2000,
            payment_method=payment_method,
            notes=notes
        )
        
        # Créer les articles de commande
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                product_price=item.product.get_final_price(),
                quantity=item.quantity
            )