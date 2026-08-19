from django.contrib import admin
from .models import Category, Product, Order, OrderItem, Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'created']
    list_filter = ['rating', 'created']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'price', 'stock', 'available', 'featured', 'created', 'updated']
    list_filter = ['available', 'featured', 'created', 'updated']
    list_editable = ['price', 'stock', 'available', 'featured']
    prepopulated_fields = {'slug': ('name',)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'first_name', 'last_name', 'email', 'status', 'payment_status', 'final_total', 'created']
    list_filter = ['status', 'payment_status', 'created', 'updated']
    list_editable = ['status', 'payment_status']
    search_fields = ['order_number', 'first_name', 'last_name', 'email']
    inlines = [OrderItemInline]
