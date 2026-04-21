
def page_title(request):
    title_mapping = {
        'dashboard': 'Dashboard',
        'client_list': 'Client Management',
        'client_create': 'Register New Client',
        'client_detail': 'Client Details',
        'client_edit': 'Edit Client',
        'upload_whatsapp': 'Upload WhatsApp Chat',
    }
    
    current_url = request.resolver_match.url_name if request.resolver_match else None
    page_title = title_mapping.get(current_url, 'Admin Page')
    
    return {
        'current_page_title': page_title,  # ← This is the correct syntax
        'current_url_name': current_url,
    }