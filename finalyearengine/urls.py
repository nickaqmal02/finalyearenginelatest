
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    # Root URL redirects to login
    path('', lambda request: redirect('chat_analyzer:login'), name='root'),
    path('admin/', admin.site.urls),
    path('chat_analyzer', include('chat_analyzer.urls')),  # this line compulsory
]
