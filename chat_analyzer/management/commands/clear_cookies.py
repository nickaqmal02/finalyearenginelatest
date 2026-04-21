from django.core.management.base import BaseCommand
from django.contrib.sessions.models import Session
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Clear expired sessions and cookies data'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=1,
            help='Clear sessions older than X days (default: 1)',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Clear ALL sessions (including active)',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Clearing sessions...'))
        
        if options.get('all'):
            # Clear ALL sessions
            count = Session.objects.count()
            Session.objects.all().delete()
            self.stdout.write(self.style.SUCCESS(f'✓ Cleared ALL {count} sessions'))
        else:
            # Clear only expired sessions
            cutoff_date = timezone.now() - timedelta(days=options['days'])
            expired = Session.objects.filter(expire_date__lt=cutoff_date)
            count = expired.count()
            expired.delete()
            self.stdout.write(self.style.SUCCESS(f'✓ Cleared {count} expired sessions (older than {options["days"]} days)'))
        
        self.stdout.write(self.style.SUCCESS('✅ Session cleanup completed!'))