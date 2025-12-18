from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category

def home(request):
    """Page d'accueil"""
    featured_products = Product.objects.filter(is_featured=True, is_available=True)[:8]
    categories = Category.objects.all()[:6]
    
    context = {
        'featured_products': featured_products,
        'categories': categories
    }
    return render(request, 'home.html', context)


def product_list(request):
    """Liste des produits avec filtres"""
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()
    
    # Filtrage par catégorie
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
        selected_category = get_object_or_404(Category, slug=category_slug)
    else:
        selected_category = None
    
    # Filtrage par prix
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # Recherche
    search = request.GET.get('search')
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )
    
    # Tri
    sort = request.GET.get('sort', '-created_at')
    sort_options = {
        'newest': '-created_at',
        'price_asc': 'price',
        'price_desc': '-price',
        'popular': '-views_count'
    }
    products = products.order_by(sort_options.get(sort, '-created_at'))
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': selected_category,
        'search': search,
        'sort': sort
    }
    return render(request, 'products/list.html', context)


def product_detail(request, slug):
    """Détail d'un produit"""
    product = get_object_or_404(Product, slug=slug)
    
    # Incrémenter le compteur de vues
    product.views_count += 1
    product.save(update_fields=['views_count'])
    
    # Produits similaires
    similar_products = Product.objects.filter(
        category=product.category,
        is_available=True
    ).exclude(id=product.id)[:4]
    
    # Images supplémentaires
    images = product.images.all()
    
    context = {
        'product': product,
        'similar_products': similar_products,
        'images': images
    }
    return render(request, 'products/detail.html', context)
