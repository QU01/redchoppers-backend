from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
import uuid
from datetime import datetime
from .helicopter_models import HelicopterModel


class Heliport(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=10, unique=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    helipad_code = models.CharField(max_length=20)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='Mexico')
    
    # Landing fees
    landing_fee_mxn = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    has_landing_fee = models.BooleanField(default=False)
    fee_notes = models.TextField(blank=True, null=True)
    
    # Heliport details
    runway_length_meters = models.IntegerField(null=True, blank=True)
    elevation_feet = models.IntegerField(null=True, blank=True)
    operating_hours = models.CharField(max_length=100, default='24/7', blank=True)
    contact_info = models.TextField(blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        ordering = ['city', 'name']


class Client(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    company = models.CharField(max_length=200, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, default='Mexico')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Additional fields for premium clients
    vip_status = models.BooleanField(default=False)
    preferred_helicopter = models.ForeignKey(
        'Helicopter', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='preferred_clients'
    )
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Helicopter(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('MAINTENANCE', 'Under Maintenance'),
        ('INACTIVE', 'Inactive'),
    ]

    # Reference to helicopter model instead of hardcoded choices
    helicopter_model = models.ForeignKey(
        HelicopterModel, 
        on_delete=models.CASCADE,
        related_name='helicopters',
        null=True,  # Temporarily allow null for migration
        blank=True
    )
    registration = models.CharField(max_length=20, unique=True)
    nickname = models.CharField(max_length=100, blank=True, null=True)
    
    # Specifications (can override defaults from HelicopterModel)
    max_passengers = models.IntegerField(null=True, blank=True)
    cruise_speed_kmh = models.IntegerField(null=True, blank=True)  # km/h
    fuel_consumption_lph = models.IntegerField(null=True, blank=True)  # liters per hour
    cost_per_km = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    # Operational info
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    year_manufactured = models.IntegerField()
    total_flight_hours = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    last_maintenance = models.DateField(null=True, blank=True)
    next_maintenance = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.helicopter_model.name} ({self.registration})"
    
    @property
    def effective_max_passengers(self):
        return self.max_passengers or self.helicopter_model.default_max_passengers
    
    @property
    def effective_cruise_speed_kmh(self):
        return self.cruise_speed_kmh or self.helicopter_model.default_cruise_speed_kmh
    
    @property
    def effective_fuel_consumption_lph(self):
        return self.fuel_consumption_lph or self.helicopter_model.default_fuel_consumption_lph
    
    @property
    def effective_cost_per_km(self):
        return self.cost_per_km or self.helicopter_model.default_cost_per_km

    class Meta:
        ordering = ['helicopter_model__manufacturer', 'helicopter_model__name', 'registration']


class Quotation(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('EXPIRED', 'Expired'),
    ]

    # Unique identifiers
    quote_number = models.CharField(max_length=20, unique=True, editable=False)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='quotations')
    
    # Flight details
    is_round_trip = models.BooleanField(default=False)
    helicopter = models.ForeignKey(Helicopter, on_delete=models.CASCADE)
    passengers = models.IntegerField(default=1)
    
    # Flight metrics (calculated)
    distance_km = models.DecimalField(max_digits=8, decimal_places=2)
    distance_miles = models.DecimalField(max_digits=8, decimal_places=2)
    distance_nautical_miles = models.DecimalField(max_digits=8, decimal_places=2)
    flight_time_minutes = models.IntegerField()
    flight_time_hours = models.DecimalField(max_digits=4, decimal_places=1)
    
    # Fuel calculations
    fuel_liters = models.DecimalField(max_digits=8, decimal_places=2)
    fuel_gallons = models.DecimalField(max_digits=8, decimal_places=2)
    fuel_cost_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Cost breakdown
    base_flight_cost = models.DecimalField(max_digits=10, decimal_places=2)
    passenger_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.15)
    
    # Landing fees
    total_landing_fees_mxn = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Profit margin fields
    profit_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=25.00)  # Default 25%
    profit_amount_mxn = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    subtotal_cost_mxn = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # Cost before profit
    
    total_cost_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    cost_per_passenger = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Flight plan details
    flight_number = models.CharField(max_length=20, editable=False)
    pilot_name = models.CharField(max_length=200, default='Cpt. Ricardo Mendoza')
    weather_conditions = models.CharField(max_length=200, default='VMC - Condiciones Visuales')
    departure_time = models.TimeField(null=True, blank=True)
    
    # Business fields
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    valid_until = models.DateTimeField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # PDF generation
    pdf_generated = models.BooleanField(default=False)
    pdf_file = models.FileField(upload_to='quotations/pdfs/', null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.quote_number:
            self.quote_number = f"RC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        if not self.flight_number:
            self.flight_number = f"RC-{str(uuid.uuid4())[:4].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quote_number} - {self.client.name}"

    @property
    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.valid_until

    class Meta:
        ordering = ['-created_at']


class Waypoint(models.Model):
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name='waypoints')
    heliport = models.ForeignKey(Heliport, on_delete=models.CASCADE)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.quotation.quote_number} - {self.order}: {self.heliport.name}"


class Extra(models.Model):
    CATEGORY_CHOICES = [
        ('AMENIDADES', 'Amenidades'),
        ('BEBIDAS', 'Bebidas'),
        ('CATERING', 'Catering'),
        ('SERVICIO_ESPECIAL', 'Servicio Especial'),
        ('OPERACIONES_NOCTURNAS', 'Operaciones Nocturnas'),
        ('TRANSPORTE_TERRESTRE', 'Transporte Terrestre'),
        ('OTRO', 'Otro'),
    ]

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True, null=True)
    categoria = models.CharField(max_length=25, choices=CATEGORY_CHOICES)
    precio_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    es_por_pasajero = models.BooleanField(default=False)
    es_por_vuelo = models.BooleanField(default=True)
    esta_activo = models.BooleanField(default=True)
    
    # Especificaciones opcionales
    cantidad_disponible = models.PositiveIntegerField(null=True, blank=True)
    requiere_aviso_previo_horas = models.PositiveIntegerField(default=0)
    
    # Campos de negocio
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        tipo_precio = "por pasajero" if self.es_por_pasajero else "por vuelo"
        return f"{self.nombre} - ${self.precio_mxn} MXN {tipo_precio}"

    class Meta:
        ordering = ['categoria', 'nombre']


class CotizacionExtra(models.Model):
    cotizacion = models.ForeignKey(
        Quotation, 
        on_delete=models.CASCADE, 
        related_name='extras'
    )
    extra = models.ForeignKey(Extra, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    precio_total_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    notas = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.extra.es_por_pasajero:
            self.precio_total_mxn = self.precio_unitario_mxn * self.cantidad * self.cotizacion.passengers
        else:
            self.precio_total_mxn = self.precio_unitario_mxn * self.cantidad
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.cotizacion.quote_number} - {self.extra.nombre} (x{self.cantidad})"

    class Meta:
        ordering = ['extra__categoria', 'extra__nombre']
        unique_together = ['cotizacion', 'extra']


class PredefinedFlight(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    helicopter = models.ForeignKey(Helicopter, on_delete=models.CASCADE)
    
    # Flight details
    is_round_trip = models.BooleanField(default=False)
    duration_hours = models.DecimalField(max_digits=4, decimal_places=1)
    max_passengers = models.IntegerField(default=1)
    
    # Pre-calculated costs (base price without extras)
    base_price_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_passenger_mxn = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Marketing info
    image_url = models.URLField(blank=True, null=True)
    highlights = models.TextField(blank=True, null=True)  # JSON list of highlights
    category = models.CharField(max_length=50, default='EXECUTIVE')
    
    # Business fields
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.helicopter.helicopter_model.name}"

    class Meta:
        ordering = ['category', 'name']


class PredefinedFlightWaypoint(models.Model):
    predefined_flight = models.ForeignKey(
        PredefinedFlight, 
        on_delete=models.CASCADE, 
        related_name='waypoints'
    )
    heliport = models.ForeignKey(Heliport, on_delete=models.CASCADE)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.predefined_flight.name} - {self.order}: {self.heliport.name}"


class QuotationHistory(models.Model):
    ACTION_CHOICES = [
        ('CREATED', 'Created'),
        ('UPDATED', 'Updated'),
        ('SENT', 'Sent to Client'),
        ('VIEWED', 'Viewed by Client'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('PDF_GENERATED', 'PDF Generated'),
    ]

    quotation = models.ForeignKey(
        Quotation, 
        on_delete=models.CASCADE, 
        related_name='history'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.TextField(blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quotation.quote_number} - {self.get_action_display()}"

    class Meta:
        ordering = ['-timestamp']
