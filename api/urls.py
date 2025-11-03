from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create a router and register our viewsets with it.
router = DefaultRouter()
router.register(r'vehicle-makes', views.VehicleMakeViewSet, basename='vehiclemake')
router.register(r'vehicle-models', views.VehicleModelViewSet, basename='vehiclemodel')
router.register(r'error-codes', views.ErrorCodeViewSet, basename='errorcode')
router.register(r'codes', views.CodeViewSet, basename='code')
router.register(r'fuel-types', views.FuelTypeViewSet, basename='fueltype')
router.register(r'user-devices', views.UserDeviceViewSet, basename='userdevice')
router.register(r'ads', views.AdsViewSet, basename='ads')
router.register(r'customers', views.CustomerViewSet, basename='customer')
router.register(r'scan-reports', views.CarScanningReportViewSet, basename='carscanningreport')

# The API URLs are now determined automatically by the router.
urlpatterns = [
    path('', include(router.urls)),
    
    # This is the new URL for our dashboard stats
    path('dashboard-stats/', views.DashboardStatsView.as_view(), name='dashboard-stats'),
]