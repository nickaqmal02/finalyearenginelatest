from django.core.management.base import BaseCommand
from chat_analyzer.models import Client, Admin

class Command(BaseCommand):
    help = 'Generate test clients for development'
    
    def add_arguments(self, parser):
        parser.add_argument('count', type=int, help='Number of clients to generate')
        parser.add_argument('--admin', type=str, default='admin', help='Admin username')
        parser.add_argument('--clear', action='store_true', help='Clear existing clients first')
    
    def handle(self, *args, **options):
        count = options['count']
        admin_username = options['admin']
        clear_existing = options['clear']
        
        # Get admin
        try:
            admin = Admin.objects.get(username=admin_username)
        except Admin.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Admin "{admin_username}" not found!'))
            self.stdout.write('Available admins:')
            for a in Admin.objects.all():
                self.stdout.write(f'  - {a.username}')
            return
        
        # Clear existing clients if requested
        if clear_existing:
            deleted = Client.objects.filter(registered_by=admin).count()
            Client.objects.filter(registered_by=admin).delete()
            self.stdout.write(self.style.WARNING(f'🗑️ Cleared {deleted} existing clients'))
        
        # Sample data for 20 clients
        clients_data = [
            ("ahmad_abdullah", "+60 16-935 4580", "Ahmad Abdullah", "Alia", "No 1, Jalan Merdeka, KL"),
            ("sarah_tan", "+60 12-345 6789", "Sarah Tan", "Adam", "No 2, Jalan Sultan, PJ"),
            ("raj_kumar", "+60 11-222 3333", "Raj Kumar", "Arjun", "No 3, Jalan Raja, Shah Alam"),
            ("mei_wong", "+60 19-888 7777", "Mei Wong", "Little Mei", "No 4, Jalan Tuanku, Subang"),
            ("david_smith", "+60 17-666 5555", "David Smith", "Baby David", "No 5, Jalan Bersih, Cheras"),
            ("lisa_lim", "+60 18-444 9999", "Lisa Lim", "Lisa Jr", "No 6, Jalan Ampang, KL"),
            ("mohamed_ali", "+60 14-333 2222", "Mohamed Ali", "Ahmad", "No 7, Jalan Klang, PJ"),
            ("priya_raju", "+60 13-777 1111", "Priya Raju", "Vikram", "No 8, Jalan Ipoh, KL"),
            ("john_lee", "+60 16-555 4444", "John Lee", "Johnny", "No 9, Jalan Kuching, PJ"),
            ("siti_nur", "+60 12-999 8888", "Siti Nur", "Aisyah", "No 10, Jalan Melaka, Shah Alam"),
            ("ahmad_fauzi", "+60 11-777 6666", "Ahmad Fauzi", "Fatimah", "No 11, Jalan Johor, Subang"),
            ("tan_sri", "+60 19-555 4444", "Tan Sri", "Tan Junior", "No 12, Jalan Perak, Cheras"),
            ("kumar_anand", "+60 17-333 2222", "Kumar Anand", "Anand", "No 13, Jalan Sabah, KL"),
            ("wong_mei", "+60 18-111 9999", "Wong Mei", "Mei Mei", "No 14, Jalan Sarawak, PJ"),
            ("chong_wei", "+60 14-888 7777", "Chong Wei", "Wei Wei", "No 15, Jalan Terengganu, Shah Alam"),
            ("raj_singh", "+60 13-666 5555", "Raj Singh", "Singh", "No 16, Jalan Kelantan, Subang"),
            ("lim_siew", "+60 16-444 3333", "Lim Siew", "Siew Ling", "No 17, Jalan Pahang, Cheras"),
            ("ng_keat", "+60 12-222 1111", "Ng Keat", "Keat Keat", "No 18, Jalan Pulau Pinang, KL"),
            ("teh_eng", "+60 11-999 8888", "Teh Eng", "Eng Eng", "No 19, Jalan Perlis, PJ"),
            ("yap_siong", "+60 19-777 6666", "Yap Siong", "Siong Siong", "No 20, Jalan Putrajaya, Putrajaya"),
        ]
        
        # Limit to requested count
        clients_to_create = clients_data[:count]
        
        created_count = 0
        skipped_count = 0
        
        self.stdout.write(self.style.WARNING(f'\n🚀 Creating {len(clients_to_create)} clients for admin: {admin.username}\n'))
        
        for username, phone, parent, child, address in clients_to_create:
            # Check if client already exists
            if Client.objects.filter(phone_number=phone).exists():
                self.stdout.write(self.style.WARNING(f'⚠️ Skipped: {parent} (phone already exists)'))
                skipped_count += 1
                continue
            
            # Create client
            client = Client.objects.create(
                username=username,
                phone_number=phone,
                parent_name=parent,
                child_name=child,
                address=address,
                status='active',
                registered_by=admin
            )
            created_count += 1
            self.stdout.write(f'✅ {created_count:2}. {parent} - {phone}')
        
        # Summary
        self.stdout.write(self.style.SUCCESS(f'\n{"="*60}'))
        self.stdout.write(self.style.SUCCESS(f'📊 GENERATION SUMMARY'))
        self.stdout.write(self.style.SUCCESS(f'{"="*60}'))
        self.stdout.write(f'✅ Created: {created_count} clients')
        self.stdout.write(f'⚠️ Skipped: {skipped_count} clients (already exist)')
        self.stdout.write(f'📞 Total clients in DB: {Client.objects.filter(registered_by=admin).count()}')
        self.stdout.write(f'{"="*60}\n')