from django.core.management.base import BaseCommand
from quotations.models import Heliport, Client, Helicopter
from quotations.helicopter_models import HelicopterModel
from decimal import Decimal


class Command(BaseCommand):
    help = 'Populate initial data for testing'

    def handle(self, *args, **options):
        # Create heliports based on the original data
        heliports_data = [
            {
                'name': 'Aeropuerto Internacional Benito Juárez',
                'code': 'MEX',
                'latitude': Decimal('19.4363'),
                'longitude': Decimal('-99.0721'),
                'helipad_code': 'H1-MMMX',
                'city': 'Ciudad de México'
            },
            {
                'name': 'Helipuerto Santa Fe',
                'code': 'SFE',
                'latitude': Decimal('19.3598'),
                'longitude': Decimal('-99.2576'),
                'helipad_code': 'H-SFE',
                'city': 'Ciudad de México'
            },
            {
                'name': 'Helipuerto Las Lomas',
                'code': 'LOM',
                'latitude': Decimal('19.4284'),
                'longitude': Decimal('-99.2456'),
                'helipad_code': 'H-LOM',
                'city': 'Ciudad de México'
            },
            {
                'name': 'Aeropuerto Internacional Miguel Hidalgo',
                'code': 'GDL',
                'latitude': Decimal('20.5218'),
                'longitude': Decimal('-103.3111'),
                'helipad_code': 'H2-MMGL',
                'city': 'Guadalajara'
            },
            {
                'name': 'Aeropuerto Internacional Mariano Escobedo',
                'code': 'MTY',
                'latitude': Decimal('25.7785'),
                'longitude': Decimal('-100.1067'),
                'helipad_code': 'H3-MMMY',
                'city': 'Monterrey'
            },
            {
                'name': 'Aeropuerto Internacional de Cancún',
                'code': 'CUN',
                'latitude': Decimal('21.0365'),
                'longitude': Decimal('-86.8771'),
                'helipad_code': 'H4-MMUN',
                'city': 'Cancún'
            },
            {
                'name': 'Aeropuerto Internacional Gustavo Díaz Ordaz',
                'code': 'PVR',
                'latitude': Decimal('20.6801'),
                'longitude': Decimal('-105.2544'),
                'helipad_code': 'H5-MMPR',
                'city': 'Puerto Vallarta'
            },
            {
                'name': 'Helipuerto Polanco Executive',
                'code': 'POL',
                'latitude': Decimal('19.4326'),
                'longitude': Decimal('-99.1949'),
                'helipad_code': 'H-POL',
                'city': 'Ciudad de México'
            }
        ]

        # Create heliports
        for heliport_data in heliports_data:
            heliport, created = Heliport.objects.get_or_create(
                code=heliport_data['code'],
                defaults=heliport_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created heliport: {heliport.name}')
                )

        # Create sample clients
        clients_data = [
            {
                'name': 'Juan Carlos Mendoza',
                'email': 'jc.mendoza@example.com',
                'phone': '+52 55 1234 5678',
                'company': 'Grupo Empresarial MXN',
                'city': 'Ciudad de México',
                'vip_status': True
            },
            {
                'name': 'María Elena Rodríguez',
                'email': 'me.rodriguez@example.com',
                'phone': '+52 33 2345 6789',
                'company': 'Corporativo Guadalajara SA',
                'city': 'Guadalajara',
                'vip_status': False
            },
            {
                'name': 'Roberto Silva',
                'email': 'r.silva@example.com',
                'phone': '+52 81 3456 7890',
                'company': 'Industrias del Norte',
                'city': 'Monterrey',
                'vip_status': True
            }
        ]

        # Create clients
        for client_data in clients_data:
            client, created = Client.objects.get_or_create(
                email=client_data['email'],
                defaults=client_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created client: {client.name}')
                )

        # Create sample helicopters
        helicopters_data = [
            {
                'helicopter_model': 'BELL_407',
                'registration': 'XC-ABC',
                'nickname': 'Red Eagle',
                'year_manufactured': 2020
            },
            {
                'helicopter_model': 'AIRBUS_H145',
                'registration': 'XC-DEF',
                'nickname': 'Sky Master',
                'year_manufactured': 2021
            },
            {
                'helicopter_model': 'BELL_429',
                'registration': 'XC-GHI',
                'nickname': 'Wind Dancer',
                'year_manufactured': 2019
            }
        ]

        # Create helicopters
        for helicopter_data in helicopters_data:
            model_code = helicopter_data.pop('helicopter_model')
            try:
                helicopter_model = HelicopterModel.objects.get(model_code=model_code)
                helicopter_data['helicopter_model'] = helicopter_model
                
                helicopter, created = Helicopter.objects.get_or_create(
                    registration=helicopter_data['registration'],
                    defaults=helicopter_data
                )
                if created:
                    self.stdout.write(
                        self.style.SUCCESS(f'Successfully created helicopter: {helicopter.registration}')
                    )
            except HelicopterModel.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Helicopter model {model_code} not found')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated initial data!')
        )