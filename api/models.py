from django.db import models
from django.conf import settings
from django.contrib.auth.models import User

# --- Franchise and Mechanic Models ---
class Franchise(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('disabled', 'Disabled')]
    owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owned_franchise')
    dealer_code = models.CharField(max_length=50, unique=True)
    company_name = models.CharField(max_length=200)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    contact_1 = models.CharField(max_length=20, blank=True)
    contact_2 = models.CharField(max_length=20, blank=True)
    contact_3 = models.CharField(max_length=20, blank=True)
    website_link = models.URLField(blank=True)
    show_website_on_our_site = models.BooleanField(default=False)
    logo = models.ImageField(upload_to='franchise_logos/', blank=True, null=True)
    start_date = models.DateField()
    expiry_date = models.DateField()
    show_on_website = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    is_approved = models.BooleanField(default=False) 
    def __str__(self): return self.company_name

class MechanicProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    franchise = models.ForeignKey(Franchise, on_delete=models.CASCADE, related_name='mechanics')
    def __str__(self): return f"{self.user.username} @ {self.franchise.company_name}"

# --- Customer Model ---
class Customer(models.Model):
    franchise = models.ForeignKey(Franchise, on_delete=models.CASCADE, related_name='customers')
    name = models.CharField(max_length=200)
    country = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    company_name = models.CharField(max_length=200, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    vehicle_make = models.ForeignKey('VehicleMake', on_delete=models.SET_NULL, null=True, blank=True)
    vehicle_model = models.ForeignKey('VehicleModel', on_delete=models.SET_NULL, null=True, blank=True)
    fuel_type = models.ForeignKey('FuelType', on_delete=models.SET_NULL, null=True, blank=True)
    manufacturing_year = models.IntegerField(null=True, blank=True)
    licence_plate = models.CharField(max_length=20, blank=True)
    odo_meter_reading = models.IntegerField(default=0, null=True, blank=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

# --- Code & Vehicle Models (Unchanged) ---
class Code(models.Model):
    code_category = models.CharField(max_length=10)
    code_no = models.CharField(max_length=10)
    symptoms = models.TextField(blank=True, null=True)
    problems = models.TextField(blank=True, null=True)
    solution = models.TextField(blank=True, null=True)
    def __str__(self): return f"{self.code_category}{self.code_no}"

class ErrorCode(models.Model):
    code_category = models.CharField(max_length=10)
    code_no = models.CharField(max_length=20)
    def __str__(self): return f"{self.code_category}{self.code_no}"

class VehicleMake(models.Model):
    manufacturer_name = models.CharField(max_length=100)
    def __str__(self): return self.manufacturer_name

class VehicleModel(models.Model):
    make = models.ForeignKey(VehicleMake, on_delete=models.CASCADE, related_name='models')
    model_name = models.CharField(max_length=100)
    def __str__(self): return f"{self.make.manufacturer_name} {self.model_name}"

class FuelType(models.Model):
    name = models.CharField(max_length=50)
    def __str__(self): return self.name

class Ads(models.Model):
    product_name = models.CharField(max_length=200)
    product_image = models.ImageField(upload_to='ads/', blank=True, null=True)
    terms_and_conditions = models.TextField()
    features = models.TextField()
    def __str__(self): return self.product_name
    class Meta: verbose_name_plural = "Ads"

class UserDevice(models.Model):
    franchise = models.ForeignKey(Franchise, on_delete=models.CASCADE, related_name='devices')
    device_address = models.CharField(max_length=100, unique=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.franchise.company_name} - {self.device_address}"

# --- UPDATED CarScanningReport MODEL ---
class CarScanningReport(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    scan_date = models.DateTimeField(auto_now_add=True)
    
    # NEW FIELDS:
    # Stores the "Pass/Fail" table from the PDF
    scan_status = models.JSONField(default=dict, blank=True) 
    
    # Stores the raw map of codes found, e.g., {"P0101": "Mass Air Flow...", ...}
    found_codes = models.JSONField(default=dict, blank=True) 
    
    # Stores the mechanic's ticked suggestions
    mechanic_suggestions = models.JSONField(default=list, blank=True)
    
    # This will hold the final PDF file, but we'll leave it blank for now
    result_file = models.FileField(upload_to='reports/', blank=True, null=True) 

    def __str__(self):
        return f"Report for {self.customer.name} on {self.scan_date.date()}"