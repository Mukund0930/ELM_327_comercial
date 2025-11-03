from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Franchise, MechanicProfile, VehicleMake, VehicleModel, ErrorCode, Code, FuelType,
    UserDevice, Ads, Customer, CarScanningReport
)

# New Serializer for the Franchise model
class FranchiseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Franchise
        fields = '__all__'

# New Serializer for the Mechanic Profile
class MechanicProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MechanicProfile
        fields = '__all__'

# --- THIS IS THE UPDATED SERIALIZER ---
class RegistrationSerializer(serializers.Serializer):
    # User fields
    email = serializers.EmailField()
    username = serializers.CharField(max_length=100)
    password = serializers.CharField(write_only=True)

    # Franchise fields
    company_name = serializers.CharField(max_length=200)
    dealer_code = serializers.CharField(max_length=50)
    start_date = serializers.DateField()
    expiry_date = serializers.DateField()
    contact_1 = serializers.CharField(max_length=20)
    
    # --- NEW FIELD ---
    device_address = serializers.CharField(max_length=100)
    
    
    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with that username already exists.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with that email already exists.")
        return value

    def validate_dealer_code(self, value):
        if Franchise.objects.filter(dealer_code=value).exists():
            raise serializers.ValidationError("A franchise with that dealer code already exists.")
        return value
        
    # --- NEW VALIDATION ---
    def validate_device_address(self, value):
        if UserDevice.objects.filter(device_address=value).exists():
            raise serializers.ValidationError("This device is already registered to another franchise.")
        return value

    def create(self, validated_data):
        # Create the User (the mechanic)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        
        # Create the Franchise (the company)
        franchise = Franchise.objects.create(
            owner=user,
            company_name=validated_data['company_name'],
            dealer_code=validated_data['dealer_code'],
            start_date=validated_data['start_date'],
            expiry_date=validated_data['expiry_date'],
            contact_1=validated_data['contact_1'],
            is_approved=False, # Admin must approve
            status='active'
        )
        
        # Link them together with the MechanicProfile
        MechanicProfile.objects.create(user=user, franchise=franchise)
        
        # --- NEW LOGIC: Save the Device ID ---
        UserDevice.objects.create(
            franchise=franchise,
            device_address=validated_data['device_address']
        )
        
        return user


# --- Existing Serializers (Unchanged) ---

class CodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Code
        fields = '__all__'

class ErrorCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ErrorCode
        fields = '__all__'

class VehicleMakeSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleMake
        fields = ['id', 'manufacturer_name']

class VehicleModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleModel
        fields = ['id', 'make', 'model_name']

class FuelTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FuelType
        fields = ['id', 'name']

class UserDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserDevice
        fields = '__all__'

class AdsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ads
        fields = '__all__'

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'id', 'franchise', 'name', 'country', 'state', 'city', 'address',
            'company_name', 'phone_number', 'email', 'website', 'vehicle_make',
            'vehicle_model', 'fuel_type', 'manufacturing_year', 'licence_plate',
            'odo_meter_reading', 'registered_at'
        ]
        read_only_fields = ('franchise',) 

class CarScanningReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarScanningReport
        fields = '__all__'