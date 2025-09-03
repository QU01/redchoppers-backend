from django.core.management.base import BaseCommand
from quotations.helicopter_models import HelicopterModel


class Command(BaseCommand):
    help = 'Populate initial helicopter models'

    def handle(self, *args, **options):
        helicopter_models = [
            {
                'name': 'Bell 407GXi',
                'manufacturer': 'Bell',
                'model_code': 'BELL_407',
                'default_max_passengers': 6,
                'default_cruise_speed_kmh': 240,
                'default_fuel_consumption_lph': 220,
                'default_cost_per_km': 95.00,
                'max_range_km': 610,
                'service_ceiling_feet': 20000,
                'empty_weight_kg': 1355,
                'max_takeoff_weight_kg': 2268,
                'description': 'Helicóptero ejecutivo de última generación con aviónica de vidrio Garmin G1000H'
            },
            {
                'name': 'Airbus H145',
                'manufacturer': 'Airbus',
                'model_code': 'AIRBUS_H145',
                'default_max_passengers': 8,
                'default_cruise_speed_kmh': 250,
                'default_fuel_consumption_lph': 240,
                'default_cost_per_km': 110.00,
                'max_range_km': 665,
                'service_ceiling_feet': 23000,
                'empty_weight_kg': 1770,
                'max_takeoff_weight_kg': 3700,
                'description': 'Helicóptero bimotor para operaciones VIP y ejecutivas'
            },
            {
                'name': 'Bell 429 GlobalRanger',
                'manufacturer': 'Bell',
                'model_code': 'BELL_429',
                'default_max_passengers': 7,
                'default_cruise_speed_kmh': 260,
                'default_fuel_consumption_lph': 250,
                'default_cost_per_km': 120.00,
                'max_range_km': 760,
                'service_ceiling_feet': 20000,
                'empty_weight_kg': 1785,
                'max_takeoff_weight_kg': 3175,
                'description': 'Helicóptero ejecutivo con gran cabina y alta velocidad de crucero'
            },
            {
                'name': 'Airbus H130',
                'manufacturer': 'Airbus',
                'model_code': 'AIRBUS_H130',
                'default_max_passengers': 7,
                'default_cruise_speed_kmh': 230,
                'default_fuel_consumption_lph': 200,
                'default_cost_per_km': 90.00,
                'max_range_km': 610,
                'service_ceiling_feet': 23000,
                'empty_weight_kg': 1390,
                'max_takeoff_weight_kg': 2500,
                'description': 'Helicóptero silencioso ideal para turismo ejecutivo y VIP'
            }
        ]
        
        for model_data in helicopter_models:
            helicopter_model, created = HelicopterModel.objects.get_or_create(
                model_code=model_data['model_code'],
                defaults=model_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created helicopter model: {helicopter_model.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Helicopter model already exists: {helicopter_model.name}')
                )