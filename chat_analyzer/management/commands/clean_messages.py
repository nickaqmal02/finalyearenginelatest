import time
from django.core.management.base import BaseCommand
from chat_analyzer.services.text_cleaner import cleaner

class Command(BaseCommand):
    help = 'Clean all messages (fast & robust)'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-clean ALL messages (not just NULL)'
        )
        parser.add_argument(
            '--chunk',
            type=int,
            default=500,
            help='Chunk size for batch processing (default: 500)'
        )
    
    def handle(self, *args, **options):
        start_time = time.time()
        
        self.stdout.write("=" * 50)
        self.stdout.write("🧹 TEXT CLEANING STARTED")
        self.stdout.write("=" * 50)
        
        from chat_analyzer.models import Conversation
        
        if options['force']:
            # Re-clean everything
            self.stdout.write("Force mode: Re-cleaning ALL messages...")
            conversations = Conversation.objects.all()
        else:
            # Only clean NULL cleaned_text
            self.stdout.write("Normal mode: Cleaning messages without cleaned_text...")
            conversations = Conversation.objects.filter(cleaned_text__isnull=True)
        
        total = conversations.count()
        
        if total == 0:
            self.stdout.write(self.style.SUCCESS("✅ No messages need cleaning!"))
            return
        
        self.stdout.write(f"📊 Found {total} messages to clean")
        
        # Process in chunks
        chunk_size = options['chunk']
        cleaned_count = 0
        updates = []
        
        for i, conv in enumerate(conversations.iterator(), 1):
            # Clean the message
            cleaned = cleaner.clean_whatsapp_text(conv.message)
            
            # Store for bulk update
            conv.cleaned_text = cleaned
            updates.append(conv)
            
            # Update in chunks
            if len(updates) >= chunk_size:
                Conversation.objects.bulk_update(updates, ['cleaned_text'])
                cleaned_count += len(updates)
                
                # Show progress
                progress = (cleaned_count / total) * 100
                self.stdout.write(f"   Progress: {cleaned_count}/{total} ({progress:.1f}%)")
                
                updates = []
        
        # Update remaining
        if updates:
            Conversation.objects.bulk_update(updates, ['cleaned_text'])
            cleaned_count += len(updates)
        
        elapsed_time = time.time() - start_time
        
        self.stdout.write("=" * 50)
        self.stdout.write(self.style.SUCCESS(f"✅ CLEANING COMPLETE"))
        self.stdout.write(f"   Messages cleaned: {cleaned_count}")
        self.stdout.write(f"   Time taken: {elapsed_time:.2f} seconds")
        self.stdout.write(f"   Speed: {cleaned_count / elapsed_time:.1f} msg/sec")
        self.stdout.write("=" * 50)