from django.core.management.base import BaseCommand
from django.core.cache import cache
from django.contrib.sessions.models import Session
from django.conf import settings
import os

class Command(BaseCommand):
    help = 'Clear all cache, sessions, and temporary files'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--sessions-only',
            action='store_true',
            help='Clear only sessions',
        )
        parser.add_argument(
            '--cache-only',
            action='store_true',
            help='Clear only cache',
        )
        parser.add_argument(
            '--csrf-only',
            action='store_true',
            help='Clear only CSRF tokens',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Starting cleanup...'))
        
        # Clear sessions
        if not options.get('cache_only') and not options.get('csrf_only'):
            session_count = Session.objects.count()
            Session.objects.all().delete()
            self.stdout.write(self.style.SUCCESS(f'✓ Cleared {session_count} sessions'))
        
        # Clear cache
        if not options.get('sessions_only') and not options.get('csrf_only'):
            cache.clear()
            self.stdout.write(self.style.SUCCESS('✓ Cleared cache'))
        
        # Clear CSRF tokens (from database if using db cache)
        if options.get('csrf_only') or (not options.get('sessions_only') and not options.get('cache_only')):
            try:
                from django.core.cache import caches
                csrf_cache = caches['default']
                csrf_cache.clear()
                self.stdout.write(self.style.SUCCESS('✓ Cleared CSRF tokens'))
            except:
                pass
        
        # Clear temporary files
        if not options.get('sessions_only') and not options.get('cache_only') and not options.get('csrf_only'):
            media_temp = os.path.join(settings.MEDIA_ROOT, 'temp')
            if os.path.exists(media_temp):
                import shutil
                shutil.rmtree(media_temp)
                os.makedirs(media_temp)
                self.stdout.write(self.style.SUCCESS('✓ Cleared temporary files'))
        
        self.stdout.write(self.style.SUCCESS('✅ Cleanup completed successfully!'))