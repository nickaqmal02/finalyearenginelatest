from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.conf import settings
import os
import shutil

class Command(BaseCommand):
    help = 'Complete system reset (clear cache, sessions, temp files)'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--keep-media',
            action='store_true',
            help='Keep uploaded media files',
        )
        parser.add_argument(
            '--yes',
            action='store_true',
            help='Skip confirmation prompt',
        )
    
    def handle(self, *args, **options):
        # Confirmation prompt
        if not options.get('yes'):
            confirm = input(self.style.WARNING('⚠️  This will clear all sessions, cache, and temp files. Continue? [y/N]: '))
            if confirm.lower() != 'y':
                self.stdout.write(self.style.WARNING('Reset cancelled.'))
                return
        
        self.stdout.write(self.style.WARNING('Starting system reset...'))
        
        # 1. Clear sessions
        session_count = Session.objects.count()
        Session.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'✓ Cleared {session_count} sessions'))
        
        # 2. Clear cache
        cache.clear()
        self.stdout.write(self.style.SUCCESS('✓ Cleared cache'))
        
        # 3. Clear temporary files
        temp_dirs = ['temp', 'tmp', 'uploads/temp']
        for temp_dir in temp_dirs:
            temp_path = os.path.join(settings.MEDIA_ROOT, temp_dir)
            if os.path.exists(temp_path):
                shutil.rmtree(temp_path)
                os.makedirs(temp_path)
                self.stdout.write(self.style.SUCCESS(f'✓ Cleared {temp_dir}/'))
        
        # 4. Clear Django's internal cache
        try:
            call_command('clear_cache')
        except:
            pass
        
        self.stdout.write(self.style.SUCCESS('\n✅ System reset completed successfully!'))
        self.stdout.write(self.style.WARNING('Note: Database data (users, clients) was NOT deleted.'))
        self.stdout.write('You can now restart your server and login again.')