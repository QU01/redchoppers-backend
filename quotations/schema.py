import graphene
from graphene_django import DjangoObjectType

from decimal import Decimal
from datetime import datetime, timedelta
from django.utils import timezone
import math

from .models import Heliport, Client, Helicopter, Quotation, QuotationHistory, Waypoint, Extra, CotizacionExtra, PredefinedFlight, PredefinedFlightWaypoint
from .helicopter_models import HelicopterModel


class HeliportType(DjangoObjectType):
    latitude = graphene.Float()
    longitude = graphene.Float()

    class Meta:
        model = Heliport
        fields = "__all__"

    def resolve_latitude(self, info):
        return float(self.latitude)

    def resolve_longitude(self, info):
        return float(self.longitude)


class ClientType(DjangoObjectType):
    class Meta:
        model = Client
        fields = "__all__"


class HelicopterModelType(DjangoObjectType):
    class Meta:
        model = HelicopterModel
        fields = "__all__"


class HelicopterType(DjangoObjectType):
    effective_max_passengers = graphene.Int()
    effective_cruise_speed_kmh = graphene.Int()
    effective_fuel_consumption_lph = graphene.Int()
    effective_cost_per_km = graphene.Float()
    
    class Meta:
        model = Helicopter
        fields = "__all__"
    
    def resolve_effective_max_passengers(self, info):
        return self.effective_max_passengers
    
    def resolve_effective_cruise_speed_kmh(self, info):
        return self.effective_cruise_speed_kmh
    
    def resolve_effective_fuel_consumption_lph(self, info):
        return self.effective_fuel_consumption_lph
    
    def resolve_effective_cost_per_km(self, info):
        return float(self.effective_cost_per_km)


class QuotationType(DjangoObjectType):
    class Meta:
        model = Quotation
        fields = "__all__"


class QuotationHistoryType(DjangoObjectType):
    class Meta:
        model = QuotationHistory
        fields = "__all__"


class WaypointType(DjangoObjectType):
    class Meta:
        model = Waypoint
        fields = "__all__"


class ExtraType(DjangoObjectType):
    class Meta:
        model = Extra
        fields = "__all__"


class CotizacionExtraType(DjangoObjectType):
    class Meta:
        model = CotizacionExtra
        fields = "__all__"


class PredefinedFlightWaypointType(DjangoObjectType):
    class Meta:
        model = PredefinedFlightWaypoint
        fields = "__all__"


class PredefinedFlightType(DjangoObjectType):
    highlights_list = graphene.List(graphene.String)
    
    class Meta:
        model = PredefinedFlight
        fields = "__all__"
    
    def resolve_highlights_list(self, info):
        if self.highlights:
            import json
            try:
                return json.loads(self.highlights)
            except json.JSONDecodeError:
                return []
        return []


class Query(graphene.ObjectType):
    all_heliports = graphene.List(HeliportType)
    all_clients = graphene.List(ClientType)
    all_helicopter_models = graphene.List(HelicopterModelType)
    all_helicopters = graphene.List(HelicopterType)
    all_quotations = graphene.List(QuotationType)
    all_extras = graphene.List(ExtraType)
    all_predefined_flights = graphene.List(PredefinedFlightType)
    featured_predefined_flights = graphene.List(PredefinedFlightType)
    
    heliport = graphene.Field(HeliportType, id=graphene.Int())
    client = graphene.Field(ClientType, id=graphene.Int())
    helicopter_model = graphene.Field(HelicopterModelType, id=graphene.Int())
    helicopter = graphene.Field(HelicopterType, id=graphene.Int())
    quotation = graphene.Field(QuotationType, id=graphene.Int())
    extra = graphene.Field(ExtraType, id=graphene.Int())
    predefined_flight = graphene.Field(PredefinedFlightType, id=graphene.Int())
    
    def resolve_all_heliports(self, info):
        return Heliport.objects.filter(is_active=True)
    
    def resolve_all_clients(self, info):
        return Client.objects.filter(is_active=True)
    
    def resolve_all_helicopter_models(self, info):
        return HelicopterModel.objects.filter(is_active=True)
    
    def resolve_all_helicopters(self, info):
        return Helicopter.objects.filter(status='ACTIVE')
    
    def resolve_all_quotations(self, info):
        return Quotation.objects.all()
    
    def resolve_all_extras(self, info):
        return Extra.objects.filter(esta_activo=True)
    
    def resolve_heliport(self, info, id):
        return Heliport.objects.get(pk=id)
    
    def resolve_client(self, info, id):
        return Client.objects.get(pk=id)
    
    def resolve_helicopter_model(self, info, id):
        return HelicopterModel.objects.get(pk=id)
    
    def resolve_helicopter(self, info, id):
        return Helicopter.objects.get(pk=id)
    
    def resolve_quotation(self, info, id):
        return Quotation.objects.get(pk=id)
    
    def resolve_extra(self, info, id):
        return Extra.objects.get(pk=id)
    
    def resolve_all_predefined_flights(self, info):
        return PredefinedFlight.objects.filter(is_active=True)
    
    def resolve_featured_predefined_flights(self, info):
        return PredefinedFlight.objects.filter(is_active=True, is_featured=True)
    
    def resolve_predefined_flight(self, info, id):
        return PredefinedFlight.objects.get(pk=id)


# Mutations
class CreateHeliport(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        code = graphene.String(required=True)
        latitude = graphene.Float(required=True)
        longitude = graphene.Float(required=True)
        helipad_code = graphene.String(required=True)
        city = graphene.String(required=True)
        country = graphene.String()
        landing_fee_mxn = graphene.Float()
        has_landing_fee = graphene.Boolean()
        fee_notes = graphene.String()
        runway_length_meters = graphene.Int()
        elevation_feet = graphene.Int()
        operating_hours = graphene.String()
        contact_info = graphene.String()

    heliport = graphene.Field(HeliportType)

    def mutate(self, info, name, code, latitude, longitude, helipad_code, city, 
               country="Mexico", landing_fee_mxn=0.00, has_landing_fee=False, 
               fee_notes=None, runway_length_meters=None, elevation_feet=None, 
               operating_hours="24/7", contact_info=None):
        heliport = Heliport(
            name=name,
            code=code,
            latitude=Decimal(str(latitude)),
            longitude=Decimal(str(longitude)),
            helipad_code=helipad_code,
            city=city,
            country=country,
            landing_fee_mxn=Decimal(str(landing_fee_mxn)),
            has_landing_fee=has_landing_fee,
            fee_notes=fee_notes,
            runway_length_meters=runway_length_meters,
            elevation_feet=elevation_feet,
            operating_hours=operating_hours,
            contact_info=contact_info
        )
        heliport.save()
        return CreateHeliport(heliport=heliport)


class CreateClient(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        email = graphene.String(required=True)
        phone = graphene.String(required=True)
        company = graphene.String()
        address = graphene.String()
        city = graphene.String()
        country = graphene.String()
        vip_status = graphene.Boolean()
        notes = graphene.String()

    client = graphene.Field(ClientType)

    def mutate(self, info, name, email, phone, company=None, address=None, 
               city=None, country="Mexico", vip_status=False, notes=None):
        client = Client(
            name=name,
            email=email,
            phone=phone,
            company=company,
            address=address,
            city=city,
            country=country,
            vip_status=vip_status,
            notes=notes
        )
        client.save()
        return CreateClient(client=client)


class CreateHelicopterModel(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        manufacturer = graphene.String(required=True)
        model_code = graphene.String(required=True)
        default_max_passengers = graphene.Int()
        default_cruise_speed_kmh = graphene.Int()
        default_fuel_consumption_lph = graphene.Int()
        default_cost_per_km = graphene.Float()
        max_range_km = graphene.Int()
        service_ceiling_feet = graphene.Int()
        empty_weight_kg = graphene.Int()
        max_takeoff_weight_kg = graphene.Int()
        description = graphene.String()

    helicopter_model = graphene.Field(HelicopterModelType)

    def mutate(self, info, name, manufacturer, model_code, 
               default_max_passengers=6, default_cruise_speed_kmh=240, 
               default_fuel_consumption_lph=220, default_cost_per_km=95.00,
               max_range_km=None, service_ceiling_feet=None, 
               empty_weight_kg=None, max_takeoff_weight_kg=None, description=None):
        helicopter_model = HelicopterModel(
            name=name,
            manufacturer=manufacturer,
            model_code=model_code,
            default_max_passengers=default_max_passengers,
            default_cruise_speed_kmh=default_cruise_speed_kmh,
            default_fuel_consumption_lph=default_fuel_consumption_lph,
            default_cost_per_km=Decimal(str(default_cost_per_km)),
            max_range_km=max_range_km,
            service_ceiling_feet=service_ceiling_feet,
            empty_weight_kg=empty_weight_kg,
            max_takeoff_weight_kg=max_takeoff_weight_kg,
            description=description
        )
        helicopter_model.save()
        return CreateHelicopterModel(helicopter_model=helicopter_model)


class CreateHelicopter(graphene.Mutation):
    class Arguments:
        helicopter_model_id = graphene.Int(required=True)
        registration = graphene.String(required=True)
        nickname = graphene.String()
        max_passengers = graphene.Int()
        cruise_speed_kmh = graphene.Int()
        fuel_consumption_lph = graphene.Int()
        cost_per_km = graphene.Float()
        year_manufactured = graphene.Int(required=True)

    helicopter = graphene.Field(HelicopterType)

    def mutate(self, info, helicopter_model_id, registration, year_manufactured, 
               nickname=None, max_passengers=None, cruise_speed_kmh=None, 
               fuel_consumption_lph=None, cost_per_km=None):
        helicopter_model = HelicopterModel.objects.get(pk=helicopter_model_id)
        helicopter = Helicopter(
            helicopter_model=helicopter_model,
            registration=registration,
            nickname=nickname,
            max_passengers=max_passengers,
            cruise_speed_kmh=cruise_speed_kmh,
            fuel_consumption_lph=fuel_consumption_lph,
            cost_per_km=Decimal(str(cost_per_km)) if cost_per_km else None,
            year_manufactured=year_manufactured
        )
        helicopter.save()
        return CreateHelicopter(helicopter=helicopter)


def calculate_distance(lat1, lng1, lat2, lng2):
    R = 6371  # Earth's radius in km
    lat1_rad = math.radians(float(lat1))
    lng1_rad = math.radians(float(lng1))
    lat2_rad = math.radians(float(lat2))
    lng2_rad = math.radians(float(lng2))
    
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    a = (math.sin(dlat/2) * math.sin(dlat/2) + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * 
         math.sin(dlng/2) * math.sin(dlng/2))
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


class CreateExtra(graphene.Mutation):
    class Arguments:
        nombre = graphene.String(required=True)
        descripcion = graphene.String()
        categoria = graphene.String(required=True)
        precio_mxn = graphene.Float(required=True)
        es_por_pasajero = graphene.Boolean()
        es_por_vuelo = graphene.Boolean()
        cantidad_disponible = graphene.Int()
        requiere_aviso_previo_horas = graphene.Int()

    extra = graphene.Field(ExtraType)

    def mutate(self, info, nombre, categoria, precio_mxn, descripcion=None,
               es_por_pasajero=False, es_por_vuelo=True, cantidad_disponible=None, 
               requiere_aviso_previo_horas=0):
        extra = Extra(
            nombre=nombre,
            descripcion=descripcion,
            categoria=categoria,
            precio_mxn=Decimal(str(precio_mxn)),
            es_por_pasajero=es_por_pasajero,
            es_por_vuelo=es_por_vuelo,
            cantidad_disponible=cantidad_disponible,
            requiere_aviso_previo_horas=requiere_aviso_previo_horas
        )
        extra.save()
        return CreateExtra(extra=extra)


class ExtraInput(graphene.InputObjectType):
    extraId = graphene.Int(required=True)
    cantidad = graphene.Int(required=True)
    notas = graphene.String()


class CreateQuotation(graphene.Mutation):
    class Arguments:
        clientId = graphene.Int(required=True)
        helicopterId = graphene.Int(required=True)
        passengers = graphene.Int(required=True)
        waypointIds = graphene.List(graphene.Int, required=True)
        isRoundTrip = graphene.Boolean()
        extras = graphene.List(ExtraInput)
        profitPercentage = graphene.Float()

    quotation = graphene.Field(QuotationType)

    def mutate(self, info, clientId, helicopterId, passengers, waypointIds, isRoundTrip=False, extras=None, profitPercentage=None):
        client = Client.objects.get(pk=clientId)
        helicopter = Helicopter.objects.get(pk=helicopterId)
        
        waypoints = []
        for waypoint_id in waypointIds:
            waypoints.append(Heliport.objects.get(pk=waypoint_id))

        total_distance_km = 0
        for i in range(len(waypoints) - 1):
            total_distance_km += calculate_distance(
                waypoints[i].latitude, waypoints[i].longitude,
                waypoints[i+1].latitude, waypoints[i+1].longitude
            )

        if isRoundTrip:
            total_distance_km += calculate_distance(
                waypoints[-1].latitude, waypoints[-1].longitude,
                waypoints[0].latitude, waypoints[0].longitude
            )

        # Conversions
        distance_miles = total_distance_km * 0.621371
        distance_nautical_miles = total_distance_km * 0.539957
        
        # Flight time calculations
        flight_time_hours = total_distance_km / helicopter.effective_cruise_speed_kmh
        flight_time_minutes = round(flight_time_hours * 60)
        
        # Fuel calculations
        fuel_liters = flight_time_hours * helicopter.effective_fuel_consumption_lph
        fuel_gallons = fuel_liters * 0.264172
        fuel_cost_per_liter = 32  # MXN per liter Jet A-1
        fuel_cost = fuel_liters * fuel_cost_per_liter
        
        # Cost calculations
        base_flight_cost = total_distance_km * float(helicopter.effective_cost_per_km)
        passenger_multiplier = 1.4 if passengers > 4 else 1.15
        flight_cost = (base_flight_cost + fuel_cost) * passenger_multiplier
        
        # Calculate extras cost
        extras_cost = 0
        if extras:
            for extra_input in extras:
                extra = Extra.objects.get(pk=extra_input.extraId)
                if extra.es_por_pasajero:
                    extras_cost += float(extra.precio_mxn) * extra_input.cantidad * passengers
                else:
                    extras_cost += float(extra.precio_mxn) * extra_input.cantidad
        
        # Calculate landing fees
        landing_fees_cost = 0
        for waypoint in waypoints:
            if waypoint.has_landing_fee:
                landing_fees_cost += float(waypoint.landing_fee_mxn)
        
        # Calculate subtotal (before profit)
        subtotal_cost = flight_cost + extras_cost + landing_fees_cost
        
        # Calculate profit
        profit_percent = profitPercentage if profitPercentage is not None else 25.00
        profit_amount = subtotal_cost * (profit_percent / 100)
        
        # Calculate total cost (subtotal + profit)
        total_cost = subtotal_cost + profit_amount
        cost_per_passenger = total_cost / passengers
        
        # Valid until (30 days from now)
        valid_until = timezone.now() + timedelta(days=30)
        
        quotation = Quotation(
            client=client,
            helicopter=helicopter,
            passengers=passengers,
            is_round_trip=isRoundTrip,
            distance_km=Decimal(str(round(total_distance_km, 2))),
            distance_miles=Decimal(str(round(distance_miles, 2))),
            distance_nautical_miles=Decimal(str(round(distance_nautical_miles, 2))),
            flight_time_minutes=flight_time_minutes,
            flight_time_hours=Decimal(str(round(flight_time_hours, 1))),
            fuel_liters=Decimal(str(round(fuel_liters, 2))),
            fuel_gallons=Decimal(str(round(fuel_gallons, 2))),
            fuel_cost_mxn=Decimal(str(round(fuel_cost, 2))),
            base_flight_cost=Decimal(str(round(base_flight_cost, 2))),
            passenger_multiplier=Decimal(str(passenger_multiplier)),
            total_landing_fees_mxn=Decimal(str(round(landing_fees_cost, 2))),
            profit_percentage=Decimal(str(profit_percent)),
            profit_amount_mxn=Decimal(str(round(profit_amount, 2))),
            subtotal_cost_mxn=Decimal(str(round(subtotal_cost, 2))),
            total_cost_mxn=Decimal(str(round(total_cost, 2))),
            cost_per_passenger=Decimal(str(round(cost_per_passenger, 2))),
            valid_until=valid_until
        )
        quotation.save()

        for i, waypoint in enumerate(waypoints):
            Waypoint.objects.create(quotation=quotation, heliport=waypoint, order=i)
        
        # Create extras
        if extras:
            for extra_input in extras:
                extra = Extra.objects.get(pk=extra_input.extraId)
                CotizacionExtra.objects.create(
                    cotizacion=quotation,
                    extra=extra,
                    cantidad=extra_input.cantidad,
                    precio_unitario_mxn=extra.precio_mxn,
                    notas=getattr(extra_input, 'notas', None)
                )
        
        # Create history entry
        description = f'Quotation created for {passengers} passengers with {len(waypoints)} waypoints.'
        if isRoundTrip:
            description += ' Round trip.'
        if extras:
            description += f' With {len(extras)} extra(s).'

        QuotationHistory.objects.create(
            quotation=quotation,
            action='CREATED',
            description=description
        )
        
        return CreateQuotation(quotation=quotation)


class UpdateExtra(graphene.Mutation):
    class Arguments:
        extra_id = graphene.Int(required=True)
        nombre = graphene.String()
        descripcion = graphene.String()
        categoria = graphene.String()
        precio_mxn = graphene.Float()
        es_por_pasajero = graphene.Boolean()
        es_por_vuelo = graphene.Boolean()
        cantidad_disponible = graphene.Int()
        requiere_aviso_previo_horas = graphene.Int()

    extra = graphene.Field(ExtraType)

    def mutate(self, info, extra_id, **kwargs):
        extra = Extra.objects.get(pk=extra_id)
        
        for field, value in kwargs.items():
            if value is not None:
                if field == 'precio_mxn':
                    setattr(extra, field, Decimal(str(value)))
                else:
                    setattr(extra, field, value)
        
        extra.save()
        return UpdateExtra(extra=extra)


class DeleteExtra(graphene.Mutation):
    class Arguments:
        extra_id = graphene.Int(required=True)

    success = graphene.Boolean()

    def mutate(self, info, extra_id):
        try:
            extra = Extra.objects.get(pk=extra_id)
            extra.delete()
            return DeleteExtra(success=True)
        except Extra.DoesNotExist:
            return DeleteExtra(success=False)


class UpdateHeliport(graphene.Mutation):
    class Arguments:
        heliport_id = graphene.Int(required=True)
        name = graphene.String()
        code = graphene.String()
        latitude = graphene.Float()
        longitude = graphene.Float()
        helipad_code = graphene.String()
        city = graphene.String()
        country = graphene.String()
        landing_fee_mxn = graphene.Float()
        has_landing_fee = graphene.Boolean()
        fee_notes = graphene.String()
        runway_length_meters = graphene.Int()
        elevation_feet = graphene.Int()
        operating_hours = graphene.String()
        contact_info = graphene.String()

    heliport = graphene.Field(HeliportType)

    def mutate(self, info, heliport_id, **kwargs):
        heliport = Heliport.objects.get(pk=heliport_id)
        
        for field, value in kwargs.items():
            if value is not None:
                if field in ['latitude', 'longitude', 'landing_fee_mxn']:
                    setattr(heliport, field, Decimal(str(value)))
                else:
                    setattr(heliport, field, value)
        
        heliport.save()
        return UpdateHeliport(heliport=heliport)


class DeleteHeliport(graphene.Mutation):
    class Arguments:
        heliport_id = graphene.Int(required=True)

    success = graphene.Boolean()

    def mutate(self, info, heliport_id):
        try:
            heliport = Heliport.objects.get(pk=heliport_id)
            heliport.delete()
            return DeleteHeliport(success=True)
        except Heliport.DoesNotExist:
            return DeleteHeliport(success=False)


class UpdateQuotationStatus(graphene.Mutation):
    class Arguments:
        quotation_id = graphene.Int(required=True)
        status = graphene.String(required=True)

    quotation = graphene.Field(QuotationType)

    def mutate(self, info, quotation_id, status):
        quotation = Quotation.objects.get(pk=quotation_id)
        old_status = quotation.status
        quotation.status = status
        quotation.save()
        
        # Create history entry
        QuotationHistory.objects.create(
            quotation=quotation,
            action=status.upper(),
            description=f'Status changed from {old_status} to {status}'
        )
        
        return UpdateQuotationStatus(quotation=quotation)


class CreatePredefinedFlight(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        description = graphene.String()
        helicopterId = graphene.Int(required=True)
        isRoundTrip = graphene.Boolean()
        durationHours = graphene.Float(required=True)
        maxPassengers = graphene.Int()
        basePriceMxn = graphene.Float(required=True)
        pricePerPassengerMxn = graphene.Float(required=True)
        waypointIds = graphene.List(graphene.Int, required=True)
        imageUrl = graphene.String()
        highlights = graphene.List(graphene.String)
        category = graphene.String()
        isFeatured = graphene.Boolean()

    predefined_flight = graphene.Field(PredefinedFlightType)

    def mutate(self, info, name, helicopterId, durationHours, basePriceMxn, pricePerPassengerMxn, waypointIds,
               description=None, isRoundTrip=False, maxPassengers=1, imageUrl=None, 
               highlights=None, category="EXECUTIVE", isFeatured=False):
        
        helicopter = Helicopter.objects.get(pk=helicopterId)
        
        # Create highlights JSON
        highlights_json = None
        if highlights:
            import json
            highlights_json = json.dumps(highlights)
        
        predefined_flight = PredefinedFlight(
            name=name,
            description=description,
            helicopter=helicopter,
            is_round_trip=isRoundTrip,
            duration_hours=Decimal(str(durationHours)),
            max_passengers=maxPassengers,
            base_price_mxn=Decimal(str(basePriceMxn)),
            price_per_passenger_mxn=Decimal(str(pricePerPassengerMxn)),
            image_url=imageUrl,
            highlights=highlights_json,
            category=category,
            is_featured=isFeatured
        )
        predefined_flight.save()
        
        # Create waypoints
        for i, waypoint_id in enumerate(waypointIds):
            heliport = Heliport.objects.get(pk=waypoint_id)
            PredefinedFlightWaypoint.objects.create(
                predefined_flight=predefined_flight,
                heliport=heliport,
                order=i
            )
        
        return CreatePredefinedFlight(predefined_flight=predefined_flight)


class QuoteFromPredefinedFlight(graphene.Mutation):
    class Arguments:
        predefinedFlightId = graphene.Int(required=True)
        clientId = graphene.Int(required=True)
        passengers = graphene.Int(required=True)
        extras = graphene.List(ExtraInput)
        profitPercentage = graphene.Float()

    quotation = graphene.Field(QuotationType)

    def mutate(self, info, predefinedFlightId, clientId, passengers, extras=None, profitPercentage=None):
        predefined_flight = PredefinedFlight.objects.get(pk=predefinedFlightId)
        client = Client.objects.get(pk=clientId)
        
        # Get waypoints from predefined flight
        waypoints_qs = predefined_flight.waypoints.all().order_by('order')
        waypoints = [wp.heliport for wp in waypoints_qs]
        
        # Calculate flight cost based on predefined pricing
        flight_cost = float(predefined_flight.base_price_mxn)
        if passengers > 1:
            flight_cost += float(predefined_flight.price_per_passenger_mxn) * (passengers - 1)
        
        # Calculate extras cost
        extras_cost = 0
        if extras:
            for extra_input in extras:
                extra = Extra.objects.get(pk=extra_input.extraId)
                if extra.es_por_pasajero:
                    extras_cost += float(extra.precio_mxn) * extra_input.cantidad * passengers
                else:
                    extras_cost += float(extra.precio_mxn) * extra_input.cantidad
        
        # Calculate landing fees
        landing_fees_cost = 0
        for waypoint in waypoints:
            if waypoint.has_landing_fee:
                landing_fees_cost += float(waypoint.landing_fee_mxn)
        
        # Calculate subtotal (before profit)
        subtotal_cost = flight_cost + extras_cost + landing_fees_cost
        
        # Calculate profit
        profit_percent = profitPercentage if profitPercentage is not None else 25.00
        profit_amount = subtotal_cost * (profit_percent / 100)
        
        # Calculate total cost (subtotal + profit)
        total_cost = subtotal_cost + profit_amount
        cost_per_passenger = total_cost / passengers
        
        # Valid until (30 days from now)
        valid_until = timezone.now() + timedelta(days=30)
        
        quotation = Quotation(
            client=client,
            helicopter=predefined_flight.helicopter,
            passengers=passengers,
            is_round_trip=predefined_flight.is_round_trip,
            distance_km=Decimal('0.00'),  # Will be calculated based on waypoints if needed
            distance_miles=Decimal('0.00'),
            distance_nautical_miles=Decimal('0.00'),
            flight_time_minutes=int(float(predefined_flight.duration_hours) * 60),
            flight_time_hours=predefined_flight.duration_hours,
            fuel_liters=Decimal('0.00'),  # Included in predefined cost
            fuel_gallons=Decimal('0.00'),
            fuel_cost_mxn=Decimal('0.00'),  # Included in predefined cost
            base_flight_cost=Decimal(str(flight_cost)),
            passenger_multiplier=Decimal('1.00'),
            total_landing_fees_mxn=Decimal(str(landing_fees_cost)),
            profit_percentage=Decimal(str(profit_percent)),
            profit_amount_mxn=Decimal(str(round(profit_amount, 2))),
            subtotal_cost_mxn=Decimal(str(round(subtotal_cost, 2))),
            total_cost_mxn=Decimal(str(round(total_cost, 2))),
            cost_per_passenger=Decimal(str(round(cost_per_passenger, 2))),
            valid_until=valid_until
        )
        quotation.save()

        # Create waypoints
        for i, waypoint in enumerate(waypoints):
            Waypoint.objects.create(quotation=quotation, heliport=waypoint, order=i)
        
        # Create extras
        if extras:
            for extra_input in extras:
                extra = Extra.objects.get(pk=extra_input.extraId)
                CotizacionExtra.objects.create(
                    cotizacion=quotation,
                    extra=extra,
                    cantidad=extra_input.cantidad,
                    precio_unitario_mxn=extra.precio_mxn,
                    notas=getattr(extra_input, 'notas', None)
                )
        
        # Create history entry
        description = f'Quotation created from predefined flight "{predefined_flight.name}" for {passengers} passengers.'
        if extras:
            description += f' With {len(extras)} extra(s).'

        QuotationHistory.objects.create(
            quotation=quotation,
            action='CREATED',
            description=description
        )
        
        return QuoteFromPredefinedFlight(quotation=quotation)


class Mutation(graphene.ObjectType):
    create_heliport = CreateHeliport.Field()
    update_heliport = UpdateHeliport.Field()
    delete_heliport = DeleteHeliport.Field()
    create_client = CreateClient.Field()
    create_helicopter_model = CreateHelicopterModel.Field()
    create_helicopter = CreateHelicopter.Field()
    create_extra = CreateExtra.Field()
    update_extra = UpdateExtra.Field()
    delete_extra = DeleteExtra.Field()
    create_quotation = CreateQuotation.Field()
    update_quotation_status = UpdateQuotationStatus.Field()
    create_predefined_flight = CreatePredefinedFlight.Field()
    quote_from_predefined_flight = QuoteFromPredefinedFlight.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)