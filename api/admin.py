from django.contrib import admin
from . import models

# Custom admin view for the Franchise
class FranchiseAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'owner', 'dealer_code', 'is_approved', 'status', 'expiry_date')
    list_filter = ('is_approved', 'status', 'city')
    search_fields = ('company_name', 'dealer_code', 'owner__username')
    
    # This makes the 'is_approved' field a clickable checkbox in the list
    list_editable = ('is_approved', 'status')

# Custom admin for mechanic profiles
class MechanicProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'franchise', 'user_email')
    search_fields = ('user__username', 'franchise__company_name')

    @admin.display(description='Email')
    def user_email(self, obj):
        return obj.user.email

# Register your models
admin.site.register(models.Franchise, FranchiseAdmin)
admin.site.register(models.MechanicProfile, MechanicProfileAdmin)
admin.site.register(models.Customer)
admin.site.register(models.Code)
admin.site.register(models.ErrorCode)
admin.site.register(models.VehicleMake)
admin.site.register(models.VehicleModel)
admin.site.register(models.FuelType)
admin.site.register(models.UserDevice)
admin.site.register(models.Ads)
admin.site.register(models.CarScanningReport)