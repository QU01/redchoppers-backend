from django.db import models


class HelicopterModel(models.Model):
    """Model to store helicopter types/models that can be registered dynamically"""
    
    name = models.CharField(max_length=100, unique=True)  # e.g., "Bell 407GXi"
    manufacturer = models.CharField(max_length=50)  # e.g., "Bell", "Airbus"
    model_code = models.CharField(max_length=20, unique=True)  # e.g., "BELL_407", "AIRBUS_H145"
    
    # Default specifications (can be overridden per helicopter)
    default_max_passengers = models.IntegerField(default=6)
    default_cruise_speed_kmh = models.IntegerField(default=240)
    default_fuel_consumption_lph = models.IntegerField(default=220)
    default_cost_per_km = models.DecimalField(max_digits=8, decimal_places=2, default=95.00)
    
    # Additional specifications
    max_range_km = models.IntegerField(null=True, blank=True)
    service_ceiling_feet = models.IntegerField(null=True, blank=True)
    empty_weight_kg = models.IntegerField(null=True, blank=True)
    max_takeoff_weight_kg = models.IntegerField(null=True, blank=True)
    
    # Operational info
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.manufacturer} {self.name}"
    
    class Meta:
        ordering = ['manufacturer', 'name']
        verbose_name = "Helicopter Model"
        verbose_name_plural = "Helicopter Models"