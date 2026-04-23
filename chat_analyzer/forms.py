from django import forms
from .models import Client, Admin, Therapist
from django.contrib.auth.hashers import check_password
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, HTML, Field
from crispy_forms.bootstrap import FormActions
from django.shortcuts import render, redirect
from django.contrib import messages

#register admin form
class AdminRegisterationForm(forms.ModelForm):
    """ form for admin registeration """
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label ='Confirm Password'
    )

    class Meta:
        model = Admin
        fields = ['username', 'name', 'phone_number', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter full name'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+60123456789'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'}),
        }
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if Admin.objects.filter(username=username).exists():
            raise forms.ValidationError('Username already exists')
        return username
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if Admin.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError('Phone number already registered')
        return phone
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('Passwords do not match')
        
        return cleaned_data
    
    def save(self, commit=True):
        admin = super().save(commit=False)
        admin.set_password(self.cleaned_data['password'])
        if commit:
            admin.save()
        return admin
    
    
""" therapist registeration forms """
class TherapistRegistrationForm(forms.ModelForm):
    """Form for Therapist registration"""
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Confirm Password'
    )
    
    class Meta:
        model = Therapist
        fields = ['username', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'}),
        }
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if Therapist.objects.filter(username=username).exists():
            raise forms.ValidationError('Username already exists')
        return username
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('Passwords do not match')
        
        return cleaned_data
    
    def save(self, commit=True):
        therapist = super().save(commit=False)
        therapist.set_password(self.cleaned_data['password'])
        if commit:
            therapist.save()
        return therapist

# ========== CLIENT FORMS (NO PASSWORD) ==========



# ========== LOGIN FORM ==========
class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username',
            'autofocus': True
        }),
        label='Username'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password'
        }),
        label='Password'
    )
    
    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        
        if username and password:
            # Check Admin first
            try:
                admin = Admin.objects.get(username=username)
                if admin.check_password(password):
                    cleaned_data['user_id'] = admin.id
                    cleaned_data['user_name'] = admin.name
                    cleaned_data['role'] = 'admin'
                    cleaned_data['user'] = admin
                    return cleaned_data
            except Admin.DoesNotExist:
                pass
            
            # Check Therapist
            try:
                therapist = Therapist.objects.get(username=username)
                if therapist.check_password(password):
                    cleaned_data['user_id'] = therapist.id
                    cleaned_data['user_name'] = therapist.username
                    cleaned_data['role'] = 'therapist'
                    cleaned_data['user'] = therapist
                    return cleaned_data
            except Therapist.DoesNotExist:
                pass
            
            raise forms.ValidationError('Invalid username or password')
        
        return cleaned_data
    
#register client from admin forms
class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['username', 'phone_number', 'parent_name', 'child_name', 'address', 'status']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+60123456789'}),
            'parent_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Parent/Guardian full name'}),
            'child_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Child name'}),
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Full address'}),
            'status': forms.Select(attrs={'class': 'form-select'}, choices=[('active', 'Active'), ('inactive', 'Inactive')]),
        }

        labels = {
            'username': 'Username',
            'phone_number': 'Phone Number',
            'parent_name': 'Parent/Gurdian Name',
            'child_name': 'Child Name',
            'address': 'Address',
            'status': 'Status',
        }


""" ::::::::::::::::: THERAPIST MANAGEMENT FROM ADMIN PAGE ::::::::::::::::::::::"""
class TherapistForm(forms.ModelForm):
    confirm_password = forms.CharField(
        widget = forms.PasswordInput(attrs={'class': 'form-control'}),
        label = 'Confirm Password'
    )

    class Meta:
        model = Therapist
        fields = ['username', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'forms-control', 'placeholder': 'Enter username'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'}),

        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if Therapist.objects.filter(username=username).exists():
            raise forms.ValidationError('USername already exists')
        
        return username 
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('passwords do not match')
        
        return cleaned_data
    
    def save(self, commit=True, admin_id=None):
        therapist = super().save(commit=False)
        therapist.set_password(self.cleaned_data['password'])
        if admin_id:
            therapist.registered_by_id = admin_id
        if commit:
            therapist.save()
        return therapist
    
class TherapistEditForm(forms.ModelForm):
    """ form for editing therapist (without password change )"""
    class Meta:
        model = Therapist
        fields = ['username', 'is_active']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if Therapist.objects.filter(username=username).exclude(id=self.instance.id).exists():
            raise forms.ValidationError('Username already exists')
        return username

class TherapistPasswordForm(forms.Form):
    """Form for changing therapist password"""
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='New Password'
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Confirm Password'
    )
    
    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if new_password and confirm_password and new_password != confirm_password:
            raise forms.ValidationError('Passwords do not match')
        
        return cleaned_data
    
""" :::::::: ======= shettle for admin manage therapist forms ======= :::::::::"""
""" :::::::: ======= NEXT STEP IS CREATING FUNCTION IN VIEWS.PY ======= ::::::::::::"""
    

""" ::: upload whatsapp forms ::: """
class WhatsAppUploadForm(forms.Form):
    file = forms.FileField(
        label='Whatsapp Chat File',
        help_text='Upload .txt file exported from Whatsapp',
        widget = forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.txt',
            'id': 'whatsappFile'
        })
    )