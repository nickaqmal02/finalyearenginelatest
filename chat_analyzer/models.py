from django.db import models
from django.contrib.auth.hashers import make_password, check_password


# Create your models here.
# admin model
class Admin(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)
    name = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username
    
    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)
    

class Client(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15, unique=True)
    parent_name = models.CharField(max_length=200)
    child_name = models.CharField(max_length=200)
    address = models.TextField(blank=True, null=True)
    registered_by = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='clients')
    assigned_therapist = models.ForeignKey('Therapist', on_delete=models.CASCADE, related_name='clients', null=True)
    status = models.CharField(max_length=50, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__ (self):
        return f"{self.parent_name} (Child: {self.child_name}) - Therapist: {self.assigned_therapist.name if self.assigned_therapist else 'Unassigned'}"
    
    class Meta:
        ordering = ['-created_at']


#changing Therapist models name to Therapist
class Therapist(models.Model):
    """ Therapist who handles clients directly """
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)
    registered_by = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name='therapist')
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=15)
    specialization = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"self.name ({self.specialization or 'Therapist'})"
    
    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)
    
    class Meta:
        ordering = ['-created_at']


class Conversation(models.Model):
    id = models.AutoField(primary_key=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='conversations', null=True, blank=True)
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    username = models.CharField(max_length=200)
    message = models.TextField()
    cleaned_text = models.TextField(blank=True, null=True)
    sentiment_analysis = models.CharField(max_length=50, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    #improvement for uploading follow batch
    upload_batch = models.CharField(max_length=100, blank=True, null=True)

    #this helpful for filtering
    is_client_message = models.BooleanField(default=True, help_text="True if message is from client, False if from admin/staff")


    def __str__ (self):
        client_name = self.client.parent_name if self.client else "unknown client"
        return f"{self.date} - {self.username}"
    
    class Meta:
        ordering = ['-date','-time'] # show the newest first


