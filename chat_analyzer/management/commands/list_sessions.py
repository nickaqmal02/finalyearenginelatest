from django.core.management.base import BaseCommand
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.contrib.auth import get_user_model
from chat_analyzer.models import Admin, Therapist

class Command(BaseCommand):
    help = 'List all active sessions'
    
    def handle(self, *args, **options):
        sessions = Session.objects.filter(expire_date__gt=timezone.now())
        
        self.stdout.write(f'\n{"="*60}')
        self.stdout.write(f'ACTIVE SESSIONS ({sessions.count()})')
        self.stdout.write(f'{"="*60}\n')
        
        for session in sessions:
            data = session.get_decoded()
            user_id = data.get('user_id')
            user_role = data.get('user_role')
            user_name = data.get('user_name', 'Unknown')
            
            self.stdout.write(f'Session Key: {session.session_key[:20]}...')
            self.stdout.write(f'  User: {user_name} ({user_role})')
            self.stdout.write(f'  Expires: {session.expire_date.strftime("%Y-%m-%d %H:%M:%S")}')
            self.stdout.write(f'  User ID: {user_id}')
            self.stdout.write('  ---')
        
        self.stdout.write(f'\n{"="*60}')