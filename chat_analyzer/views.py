from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.cache import never_cache
from django.contrib.auth.hashers import check_password
from .models import Admin, Therapist, Client
from .forms import LoginForm, ClientForm, TherapistEditForm, TherapistForm, TherapistPasswordForm, WhatsAppUploadForm
from django.views.decorators.csrf import csrf_protect
from .services.whatsapp_parser import parse_whatsapp_file
from .models import Conversation


# Create your views here.
def home(request):
    return render (request, 'chat_analyzer/base.html')

def test_context(request):
    return render(request, 'chat_analyzer/test.html')

#registeration page
def register_page(request):
    return render(request, 'chat_analyzer/auth/register.html')

# ========== AUTHENTICATION VIEWS ==========
@csrf_protect
@never_cache
def login_view(request):
    """Handle login for Admin and Therapist only"""
    
    # If already logged in, redirect
    if request.session.get('user_id') and request.session.get('user_role'):
        if request.session.get('user_role') == 'admin':
            return redirect('chat_analyzer:admin_dashboard')
        elif request.session.get('user_role') == 'therapist':
            return redirect('chat_analyzer:therapist_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Debug - print to terminal
        print(f"Login attempt - Username: '{username}'")
        
        # Check Admin
        try:
            admin = Admin.objects.get(username=username)
            print(f"Found admin: {admin.username}")
            print(f"Password check result: {admin.check_password(password)}")
            
            if admin.check_password(password):
                request.session['user_id'] = admin.id
                request.session['user_name'] = admin.name
                request.session['user_role'] = 'admin'
                messages.success(request, f'Welcome back, {admin.name}!')
                return redirect('chat_analyzer:admin_dashboard')
            else:
                print("Password mismatch for admin")
        except Admin.DoesNotExist:
            print(f"Admin '{username}' not found")
        
        # Check Therapist
        try:
            therapist = Therapist.objects.get(username=username)
            if therapist.check_password(password):
                request.session['user_id'] = therapist.id
                request.session['user_name'] = therapist.username
                request.session['user_role'] = 'therapist'
                messages.success(request, f'Welcome back, {therapist.username}!')
                return redirect('chat_analyzer:therapist_dashboard')
        except Therapist.DoesNotExist:
            pass
        
        messages.error(request, 'Invalid username or password. Please try again.')
    
    return render(request, 'chat_analyzer/auth/login.html')

def logout_view(request):
    """Handle logout"""
    request.session.flush()
    messages.info(request, 'You have been logged out.')
    return redirect('chat_analyzer:login')

def admin_register(request):
    
    if request.method == 'POST':
        username = request.POST.get('username')
        name = request.POST.get('name')
        phone_number = request.POST.get('phone_number')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        #validation
        if password != confirm_password:
            messages.error(request, 'passowrd do not match')
            return redirect('chat_analyzer:register_page')
        
        if Admin.objects.filter(username=username).exists():
            messages.error(request, 'username already exists')
            return redirect ('chat_analyzer:register_page')
        
        #if lepas semua those validation
        admin = Admin.objects.create (
            username=username,
            name=name,
            phone_number=phone_number
        )
        admin.set_password(password)
        admin.save()

        # this is for auto login
        request.session['user_id'] = admin.id
        request.session['user_role'] = 'admin'
        request.session['user_name'] = admin.name

        messages.success(request, f'welcome {admin.name}! registeration succesful.')
        return redirect('chat_analyzer:admin_dashboard')
    
    return redirect('chat_analyzer:register_page')

# register therapist form
def therapist_register(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'password does not match')
            return redirect('chat_analyzer:register_page')
        
        if Therapist.objects.filter(username=username).exists():
            messages.error(request, 'username already exists')
            return redirect('chat_analyzer:register_page')
        
        therapist = Therapist.objects.create(
            username=username,
            status='pending'

        )

        therapist.set_password(password)
        therapist.save()

        messages.success(request, 'Therapist registeration submitted! Waiting for admin approval.')
        return redirect('chat_analyzer:login')
    
    return redirect('chat_analyzer:register_page')

def client_register(request):
    """ handle client registeration """

    if request.method == 'POST':
        parent_name = request.POST.get('parent_name')
        child_name = request.POS.get('child_name')
        username = request.POST.get('username')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'password do not match')
            return redirect('chat_analyzer:register_page')
        
        # create client 
        # and also client registeration
        messages.info(request, 'registeratio submitted. An admin will contact you soon.')
        return redirect('chat_analyzer;login')

    return redirect('chat_analyzer:register_page')


""" shettle for register forms client, therapist, admin """

""" now lets settle for admin therapist and client dashboard """
def admin_dashboard(request):
    """Admin dashboard view"""
    # Check if admin is logged in
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    
    try:
        admin = Admin.objects.get(id=admin_id)
    except Admin.DoesNotExist:
        messages.error(request, 'Admin not found')
        return redirect('chat_analyzer:login')
    
    # Get statistics
    from .models import Client, Conversation
    total_clients = Client.objects.filter(registered_by=admin).count()
    total_therapists = Therapist.objects.filter(registered_by=admin).count()
    total_conversations = Conversation.objects.filter(client__registered_by=admin).count()
    recent_clients = Client.objects.filter(registered_by=admin).order_by('-created_at')[:5]
    
    context = {
        'admin': admin,
        'total_clients': total_clients,
        'total_therapists': total_therapists,
        'total_conversations': total_conversations,
        'recent_clients': recent_clients,
        'current_page_title': 'Admin Dashboard',
    }
    
    return render(request, 'chat_analyzer/admin/dashboard.html', context)

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt, csrf_protect

@csrf_protect
def test_csrf_view(request):
    """Test view to check CSRF"""
    if request.method == 'POST':
        return HttpResponse("POST successful! CSRF is working correctly.")
    
    html = '''
    <!DOCTYPE html>
    <html>
    <head><title>CSRF Test</title></head>
    <body>
        <form method="post">
            <input type="hidden" name="csrfmiddlewaretoken" value="%s">
            <button type="submit">Test POST</button>
        </form>
    </body>
    </html>
    ''' % '{{ csrf_token }}'
    
    return HttpResponse(html)

""" admin side for client by nicky :) """
def admin_client_list(request):
    """ admin list all client here """
    # check wether if admin is logged in
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    clients = Client.objects.filter(registered_by_id=admin_id).order_by('-created_at')

    return render(request, 'chat_analyzer/admin/clients/list.html', {'clients': clients})

# create client
def admin_client_create(request):
    
    # like always we check wether admin or not
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.registered_by_id = request.session['user_id']

            #linked to login admin

            client.save()
            messages.success(request, f'Client {client.parent_name} created succesfully!')

            return redirect('chat_analyzer:admin_client_list')
        else:
            messages.error(request, 'Please correct the erros below.')
    else:
        form = ClientForm()

    return render(request, 'chat_analyzer/admin/clients/create.html', {'form': form})

# client detail
def admin_client_detail(request, client_id):
    
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    client = get_object_or_404(Client, id=client_id, registered_by_id=admin_id)

    return render(request, 'chat_analyzer/admin/clients/detail.html', {'client': client})


# client edit
def admin_client_edit(request, client_id):
    """ admin: edit client """
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    client = get_object_or_404(Client, id=client_id, registered_by_id=admin_id)

    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, f'Client {client.parent_name} updated successfully')
            return redirect('chat_analyzer:admin_client_detail',client_id=client.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ClientForm( instance=client)

    return render(request, 'chat_analyzer/admin/clients/edit.html', {'form':form, 'client':client})


# delete client
def admin_client_delete(request, client_id):
        
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    client = get_object_or_404(Client, id=client_id, registered_by_id=admin_id)
    
    if request.method == 'POST':
        client_name = client.parent_name
        client.delete()
        messages.success(request, f'Client {client_name} deleted successfully!')
        return redirect('chat_analyzer:admin_client_list')
    
    return render(request, 'chat_analyzer/admin/clients/delete.html', {'client': client})

""" :::::::::::::::::::::::::: ADMIN MANAGE THERAPIST VIEWS :::::::::::::::::::::::::::::::::::: """

def admin_therapist_list(request):
    """Admin: List all therapists"""
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    therapists = Therapist.objects.filter(registered_by_id=admin_id).order_by('-created_at')
    
    
    
    
    
    return render(request, 'chat_analyzer/admin/therapists/list.html', {'therapists': therapists})

def admin_therapist_create(request):
    """Admin: Create new therapist"""
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    
    if request.method == 'POST':
        form = TherapistForm(request.POST)
        if form.is_valid():
            therapist = form.save(commit=False, admin_id=admin_id)
            therapist.save()
            messages.success(request, f'Therapist {therapist.username} created successfully!')
            return redirect('chat_analyzer:admin_therapist_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TherapistForm()
    
    return render(request, 'chat_analyzer/admin/therapists/create.html', {'form': form})

def admin_therapist_detail(request, therapist_id):
    """Admin: View therapist details"""
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    therapist = get_object_or_404(Therapist, id=therapist_id, registered_by_id=admin_id)
    
    # Get assigned clients
    assigned_clients = Client.objects.filter(assigned_to=therapist)
    
    context = {
        'therapist': therapist,
        'assigned_clients': assigned_clients,
        'client_count': assigned_clients.count(),
    }
    
    return render(request, 'chat_analyzer/admin/therapists/detail.html', context)

def admin_therapist_edit(request, therapist_id):
    """Admin: Edit therapist details"""
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    therapist = get_object_or_404(Therapist, id=therapist_id, registered_by_id=admin_id)
    
    if request.method == 'POST':
        form = TherapistEditForm(request.POST, instance=therapist)
        if form.is_valid():
            form.save()
            messages.success(request, f'Therapist {therapist.username} updated successfully!')
            return redirect('chat_analyzer:admin_therapist_detail', therapist_id=therapist.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TherapistEditForm(instance=therapist)
    
    return render(request, 'chat_analyzer/admin/therapists/edit.html', {'form': form, 'therapist': therapist})

def admin_therapist_password(request, therapist_id):
    """Admin: Reset therapist password"""
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    therapist = get_object_or_404(Therapist, id=therapist_id, registered_by_id=admin_id)
    
    if request.method == 'POST':
        form = TherapistPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            therapist.set_password(new_password)
            therapist.save()
            messages.success(request, f'Password for {therapist.username} reset successfully!')
            return redirect('chat_analyzer:admin_therapist_detail', therapist_id=therapist.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TherapistPasswordForm()
    
    return render(request, 'chat_analyzer/admin/therapists/password.html', {'form': form, 'therapist': therapist})

def admin_therapist_delete(request, therapist_id):
    """Admin: Delete therapist"""
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    therapist = get_object_or_404(Therapist, id=therapist_id, registered_by_id=admin_id)
    
    if request.method == 'POST':
        therapist_name = therapist.username
        therapist.delete()
        messages.success(request, f'Therapist {therapist_name} deleted successfully!')
        return redirect('chat_analyzer:admin_therapist_list')
    
    return render(request, 'chat_analyzer/admin/therapists/delete.html', {'therapist': therapist})



""" :::: admin upload whatsapp ::: """
def admin_upload_whatsapp(request):
    """Admin: Upload WhatsApp chat file - only imports messages newer than last message in DB"""
    
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    
    if request.method == 'POST':
        form = WhatsAppUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['file']
            
            if not uploaded_file.name.endswith('.txt'):
                messages.error(request, 'Please upload a .txt file')
                return render(request, 'chat_analyzer/admin/upload.html', {'form': form})
            
            try:
                # Read and parse file
                file_content = uploaded_file.read().decode('utf-8')
                messages_list = parse_whatsapp_file(file_content)
                
                if not messages_list:
                    messages.warning(request, 'No valid WhatsApp messages found in the file')
                    return render(request, 'chat_analyzer/admin/upload.html', {'form': form})
                
                # ========== NEW CODE: Filter by date ==========
                # Get the latest message from database
                latest_message = Conversation.objects.filter(
                    client__registered_by_id=admin_id
                ).order_by('-date', '-time').first()
                
                # Filter messages - only keep messages newer than latest in DB
                if latest_message:
                    from datetime import datetime as dt
                    latest_datetime = dt.combine(latest_message.date, latest_message.time)
                    
                    new_messages = []
                    for msg in messages_list:
                        if msg['datetime'] > latest_datetime:
                            new_messages.append(msg)
                    
                    skipped_count = len(messages_list) - len(new_messages)
                    messages_list = new_messages  # Replace with filtered list
                else:
                    skipped_count = 0
                # ========== END NEW CODE ==========
                
                if not messages_list:
                    messages.info(request, f'No new messages found. Latest message was from {latest_message.date} at {latest_message.time}')
                    return render(request, 'chat_analyzer/admin/upload.html', {'form': form})
                
                # Get all clients for this admin
                clients = Client.objects.filter(registered_by_id=admin_id)
                
                # Create lookup dictionary for matching
                client_lookup = {}
                for client in clients:
                    client_lookup[client.phone_number] = client.id
                    client_lookup[client.username] = client.id
                
                # Save messages to database
                saved_count = 0
                matched_count = 0
                unmatched_senders = set()
                
                for msg in messages_list:
                    sender = msg['username']
                    client_id = client_lookup.get(sender)
                    
                    if client_id:
                        matched_count += 1
                    else:
                        unmatched_senders.add(sender)
                    
                    Conversation.objects.create(
                        client_id=client_id,
                        date=msg['date'],
                        time=msg['time'],
                        username=sender,
                        message=msg['message'],
                        cleaned_text=None,
                        sentiment_analysis=None,
                    )
                    saved_count += 1
                
                # Show results
                if skipped_count > 0:
                    messages.info(request, f'⏭️ Skipped {skipped_count} old messages (already in database)')
                
                if unmatched_senders:
                    warning_msg = f"⚠️ {len(unmatched_senders)} sender(s) not recognized: "
                    warning_msg += ", ".join(list(unmatched_senders)[:3])
                    if len(unmatched_senders) > 3:
                        warning_msg += f" and {len(unmatched_senders) - 3} more"
                    messages.warning(request, warning_msg)
                
                messages.success(
                    request, 
                    f'✅ Imported {saved_count} new messages! '
                    f'{matched_count} messages linked to clients.'
                )
                
                return redirect('chat_analyzer:admin_conversation_list')
                
            except Exception as e:
                messages.error(request, f'Error processing file: {str(e)}')
                return render(request, 'chat_analyzer/admin/upload.html', {'form': form})
    else:
        form = WhatsAppUploadForm()
    
    return render(request, 'chat_analyzer/admin/upload.html', {'form': form})

def admin_conversation_list(request):
    """Admin: View all conversations"""
    
    if not request.session.get('user_id') or request.session.get('user_role') != 'admin':
        messages.warning(request, 'Please login as admin')
        return redirect('chat_analyzer:login')
    
    admin_id = request.session.get('user_id')
    
    # Get all conversations for clients registered by this admin
    conversations = Conversation.objects.filter(
        client__registered_by_id=admin_id
    ).select_related('client').order_by('-date', '-time')
    
    total = conversations.count()
    linked = conversations.filter(client__isnull=False).count()
    unlinked = conversations.filter(client__isnull=True).count()
    
    return render(request, 'chat_analyzer/admin/conversations/list.html', {
        'conversations': conversations,
        'total_count': total,
        'linked_count': linked,
        'unlinked_count': unlinked,
    })