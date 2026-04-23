from django.contrib import admin
from .models import Conversation,Admin, Client, Therapist

# Register your models here.
admin.site.register(Conversation)
admin.site.register(Admin)
admin.site.register(Client)
admin.site.register(Therapist)

