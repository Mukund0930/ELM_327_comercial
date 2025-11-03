from rest_framework import viewsets, permissions, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from .models import (
    Franchise, MechanicProfile, VehicleMake, VehicleModel, ErrorCode, Code, FuelType,
    UserDevice, Ads, Customer, CarScanningReport
)
from .serializers import (
    RegistrationSerializer, VehicleMakeSerializer, VehicleModelSerializer, ErrorCodeSerializer,
    CodeSerializer, FuelTypeSerializer, UserDeviceSerializer,
    AdsSerializer, CustomerSerializer, CarScanningReportSerializer
)

# --- NEW REGISTRATION AND LOGIN VIEWS ---

class RegistrationView(APIView):
    """
    Handles new mechanic/franchise registration.
    """
    permission_classes = [AllowAny] # Anyone can access this page

    def post(self, request, *args, **kwargs):
        serializer = RegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {"message": "Registration successful! Please wait for admin approval."},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomLoginView(ObtainAuthToken):
    """
    Handles login and checks if the franchise is approved.
    """
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        # --- THIS IS THE APPROVAL CHECK ---
        try:
            # Check if user is linked to a profile and an approved franchise
            if user.profile.franchise.is_approved and user.profile.franchise.status == 'active':
                token, created = Token.objects.get_or_create(user=user)
                return Response({'token': token.key})
            else:
                # Franchise is not approved or is disabled
                return Response(
                    {'error': 'Your franchise account is not yet approved or is disabled. Please contact admin.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except MechanicProfile.DoesNotExist:
            # This might be a superuser or an account with no profile
            if user.is_superuser:
                 token, created = Token.objects.get_or_create(user=user)
                 return Response({'token': token.key})
            return Response(
                {'error': 'Invalid account. No mechanic profile found.'},
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as e:
            return Response(
                {'error': f'An error occurred: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# --- UPDATED DASHBOARD, CUSTOMER, AND DEVICE VIEWS ---

def get_franchise_from_user(user):
    """Helper function to get the franchise associated with a user."""
    try:
        return user.profile.franchise
    except MechanicProfile.DoesNotExist:
        return None

class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        franchise = get_franchise_from_user(request.user)
        if not franchise:
            return Response({'error': 'User is not linked to a franchise.'}, status=400)

        total_customer = Customer.objects.filter(franchise=franchise).count()
        car_scanned_pending = 0 # Placeholder
        car_scanned_today = 0   # Placeholder

        stats = {
            'total_customer': total_customer,
            'car_scanned_pending': car_scanned_pending,
            'car_scanned_today': car_scanned_today
        }
        return Response(stats)

class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        franchise = get_franchise_from_user(self.request.user)
        if franchise:
            serializer.save(franchise=franchise) 
        else:
            raise serializers.ValidationError("User has no associated franchise.")
        
    def get_queryset(self):
        franchise = get_franchise_from_user(self.request.user)
        if franchise:
            return Customer.objects.filter(franchise=franchise)
        return Customer.objects.none() # Return no customers if no franchise

class UserDeviceViewSet(viewsets.ModelViewSet):
    serializer_class = UserDeviceSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        franchise = get_franchise_from_user(self.request.user)
        if franchise:
            serializer.save(franchise=franchise)
        else:
            raise serializers.ValidationError("User has no associated franchise.")

    def get_queryset(self):
        franchise = get_franchise_from_user(self.request.user)
        if franchise:
            return UserDevice.objects.filter(franchise=franchise)
        return UserDevice.objects.none()


# --- UNCHANGED VIEWS ---

class VehicleMakeViewSet(viewsets.ModelViewSet):
    queryset = VehicleMake.objects.all()
    serializer_class = VehicleMakeSerializer
    permission_classes = [permissions.IsAuthenticated]

class VehicleModelViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleModelSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        queryset = VehicleModel.objects.all()
        make_id = self.request.query_params.get('make_id')
        if make_id is not None:
            queryset = queryset.filter(make__id=make_id)
        return queryset

class ErrorCodeViewSet(viewsets.ModelViewSet):
    queryset = ErrorCode.objects.all()
    serializer_class = ErrorCodeSerializer
    permission_classes = [permissions.IsAuthenticated]

class CodeViewSet(viewsets.ModelViewSet):
    queryset = Code.objects.all()
    serializer_class = CodeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['code_no', 'code_category', 'symptoms', 'problems', 'solution']

class FuelTypeViewSet(viewsets.ModelViewSet):
    queryset = FuelType.objects.all()
    serializer_class = FuelTypeSerializer
    permission_classes = [permissions.IsAuthenticated]

class AdsViewSet(viewsets.ModelViewSet):
    queryset = Ads.objects.all()
    serializer_class = AdsSerializer
    permission_classes = [permissions.IsAuthenticated]

class CarScanningReportViewSet(viewsets.ModelViewSet):
    queryset = CarScanningReport.objects.all()
    serializer_class = CarScanningReportSerializer
    permission_classes = [permissions.IsAuthenticated]