from django.urls import path
from . import views

# ni macam kita create app space 
app_name = 'chat_analyzer'

urlpatterns = [
    
    path('test/', views.test_context, name='test'),
    path('test-csrf/', views.test_csrf_view, name='test_csrf'),

    #login and logout 
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    #url for registeration section
    path('register/', views.register_page, name='register_page'),
    path('register/', views.register_page, name='register_page'),
    path('register/admin/', views.admin_register, name='admin_register'),
    path('register/manager/', views.manager_register, name='manager_register'),
    
    # dashboard path
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),



    # admin client management
    path('admin/clients/', views.admin_client_list, name='admin_client_list'),
    path('admin/clients/create/', views.admin_client_create, name='admin_client_create'),
    path('admin/clients/<int:client_id>/', views.admin_client_detail, name='admin_client_detail'),
    path('admin/clients/<int:client_id>/edit/', views.admin_client_edit, name='admin_client_edit'),
    path('admin/clients/<int:client_id>/delete/', views.admin_client_delete, name='admin_client_delete'),


    # admin management for manager 
    path('admin/managers/', views.admin_manager_list, name='admin_manager_list'),
    path('admin/managers/create/', views.admin_manager_create, name='admin_manager_create'),
    path('admin/managers/<int:manager_id>/', views.admin_manager_detail, name='admin_manager_detail'),
    path('admin/managers/<int:manager_id>/edit/', views.admin_manager_edit, name='admin_manager_edit'),
    path('admin/managers/<int:manager_id>/password/', views.admin_manager_password, name='admin_manager_password'),
    path('admin/managers/<int:manager_id>/delete/', views.admin_manager_delete, name='admin_manager_delete'),

    # WhatsApp Upload & Conversations
    path('admin/upload/', views.admin_upload_whatsapp, name='admin_upload_whatsapp'),
    path('admin/conversations/', views.admin_conversation_list, name='admin_conversation_list'),

]