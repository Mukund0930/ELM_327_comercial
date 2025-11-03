from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from api.views import CustomLoginView, RegistrationView # Import new views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    
    # --- UPDATED URLS ---
    path('api/register/', RegistrationView.as_view(), name='api_register'),
    path('api-token-auth/', CustomLoginView.as_view(), name='api_token_auth'),
]

# This is to serve media files (like logos) during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)