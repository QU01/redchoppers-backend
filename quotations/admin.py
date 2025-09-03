from django.contrib import admin
from .models import Heliport, Client, Helicopter, Quotation, QuotationHistory, Waypoint
from .helicopter_models import HelicopterModel


@admin.register(Heliport)
class HeliportAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'city', 'country', 'is_active']
    list_filter = ['city', 'country', 'is_active']
    search_fields = ['name', 'code', 'city']
    ordering = ['city', 'name']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'company', 'city', 'vip_status', 'is_active']
    list_filter = ['city', 'country', 'vip_status', 'is_active']
    search_fields = ['name', 'email', 'company']
    ordering = ['name']


@admin.register(HelicopterModel)
class HelicopterModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'manufacturer', 'model_code', 'default_max_passengers', 'is_active']
    list_filter = ['manufacturer', 'is_active']
    search_fields = ['name', 'manufacturer', 'model_code']
    ordering = ['manufacturer', 'name']


@admin.register(Helicopter)
class HelicopterAdmin(admin.ModelAdmin):
    list_display = ['registration', 'helicopter_model', 'status', 'effective_max_passengers', 'year_manufactured']
    list_filter = ['helicopter_model__manufacturer', 'status', 'year_manufactured']
    search_fields = ['registration', 'nickname', 'helicopter_model__name']
    ordering = ['helicopter_model__manufacturer', 'helicopter_model__name', 'registration']


class WaypointInline(admin.TabularInline):
    model = Waypoint
    extra = 1

@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = ['quote_number', 'client', 'is_round_trip', 'total_cost_mxn', 'status', 'created_at']
    list_filter = ['status', 'is_round_trip', 'helicopter__helicopter_model__manufacturer']
    search_fields = ['quote_number', 'client__name', 'flight_number']
    readonly_fields = ['quote_number', 'flight_number']
    ordering = ['-created_at']
    inlines = [WaypointInline]


@admin.register(QuotationHistory)
class QuotationHistoryAdmin(admin.ModelAdmin):
    list_display = ['quotation', 'action', 'user', 'timestamp']
    list_filter = ['action', 'timestamp']
    search_fields = ['quotation__quote_number']
    ordering = ['-timestamp']
