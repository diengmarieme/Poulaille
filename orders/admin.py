from django.contrib import admin
from .models import Cart, CartItem, Order, OrderItem, OrderStatusHistory

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'updated_at']
    inlines = [CartItemInline]

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'product_name', 'product_price', 'quantity']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'status', 'total_amount', 'payment_status', 'created_at']
    list_filter = ['status', 'payment_status', 'payment_method', 'created_at']
    search_fields = ['order_number', 'user__username', 'user__email']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    
    actions = ['mark_confirmed', 'mark_in_preparation', 'mark_delivered']
    
    def mark_confirmed(self, request, queryset):
        queryset.update(status='confirmee')
    mark_confirmed.short_description = "Marquer comme confirmée"
    
    def mark_in_preparation(self, request, queryset):
        queryset.update(status='en_preparation')
    mark_in_preparation.short_description = "Marquer en préparation"
    
    def mark_delivered(self, request, queryset):
        queryset.update(status='livree')
    mark_delivered.short_description = "Marquer comme livrée"

@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['order', 'status', 'changed_at', 'changed_by']
    list_filter = ['status', 'changed_at']
