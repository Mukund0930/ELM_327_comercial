import csv
from django.core.management.base import BaseCommand
from api.models import Code  # Import your Code model

class Command(BaseCommand):
    help = 'Imports OBD-II codes from cleaned_obd2_codes.csv'

    def handle(self, *args, **kwargs):
        # Path to your CSV file (it's in the root folder)
        file_path = 'cleaned_obd2_codes.csv'
        
        self.stdout.write(self.style.NOTICE(f'Starting to import codes from {file_path}...'))

        # Helper function to clean "nan" values
        def clean_nan(value):
            if value.lower() == 'nan':
                return ''  # Return an empty string for 'nan'
            return value

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                # Clear all old codes first to avoid duplicates
                Code.objects.all().delete()
                self.stdout.write(self.style.WARNING('Deleted all old codes.'))

                count = 0
                for row in reader:
                    Code.objects.create(
                        code_no=row['Code'],
                        code_category=clean_nan(row['Code Category']),
                        symptoms=clean_nan(row['Symptoms']),
                        problems=clean_nan(row['Problem']),
                        solution=clean_nan(row['Solution'])
                    )
                    count += 1
                
                self.stdout.write(self.style.SUCCESS(f'Successfully imported {count} codes!'))

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'Error: File not found at {file_path}.'))
            self.stdout.write(self.style.ERROR('Please make sure "cleaned_obd2_codes.csv" is in the same folder as manage.py'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'An error occurred: {e}'))