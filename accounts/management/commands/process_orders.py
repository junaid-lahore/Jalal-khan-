from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from accounts.models import Order
import random


class Command(BaseCommand):
    help = 'Process orders through their lifecycle: confirmed -> processing -> shipped -> delivered'

    def add_arguments(self, parser):
        parser.add_argument(
            '--auto',
            action='store_true',
            help='Automatically progress all eligible orders',
        )
        parser.add_argument(
            '--order-id',
            type=int,
            help='Process specific order by ID',
        )

    def handle(self, *args, **options):
        if options['order_id']:
            self.process_specific_order(options['order_id'])
        elif options['auto']:
            self.auto_process_orders()
        else:
            self.show_order_status()

    def process_specific_order(self, order_id):
        try:
            order = Order.objects.get(id=order_id)
            self.advance_order_status(order)
        except Order.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Order with ID {order_id} not found')
            )

    def auto_process_orders(self):
        """Automatically process orders based on time elapsed"""
        now = timezone.now()
        
        # Move confirmed orders to processing (after 1 hour)
        confirmed_orders = Order.objects.filter(
            status='confirmed',
            payment_status='paid',
            updated_at__lte=now - timedelta(hours=1)
        )
        
        for order in confirmed_orders:
            order.status = 'processing'
            order.save()
            self.stdout.write(
                self.style.SUCCESS(f'Order {order.order_number} moved to PROCESSING')
            )

        # Move processing orders to shipped (after 2 days)
        processing_orders = Order.objects.filter(
            status='processing',
            updated_at__lte=now - timedelta(days=2)
        )
        
        for order in processing_orders:
            order.status = 'shipped'
            order.save()
            self.stdout.write(
                self.style.SUCCESS(f'Order {order.order_number} moved to SHIPPED')
            )

        # Move shipped orders to delivered (after 3-7 days randomly)
        shipped_orders = Order.objects.filter(
            status='shipped',
            updated_at__lte=now - timedelta(days=3)
        )
        
        for order in shipped_orders:
            # Random delivery time between 3-7 days
            delivery_days = random.randint(3, 7)
            if order.updated_at <= now - timedelta(days=delivery_days):
                order.status = 'delivered'
                order.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Order {order.order_number} moved to DELIVERED')
                )

        # Auto-complete delivered orders after 7 days (if customer doesn't confirm)
        delivered_orders = Order.objects.filter(
            status='delivered',
            updated_at__lte=now - timedelta(days=7)
        )
        
        for order in delivered_orders:
            order.status = 'completed'
            order.save()
            self.stdout.write(
                self.style.SUCCESS(f'Order {order.order_number} auto-completed')
            )

    def advance_order_status(self, order):
        """Manually advance order to next status"""
        status_progression = {
            'pending': 'confirmed',
            'confirmed': 'processing',
            'processing': 'shipped',
            'shipped': 'delivered',
            'delivered': 'completed'
        }
        
        if order.status in status_progression:
            new_status = status_progression[order.status]
            order.status = new_status
            order.save()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Order {order.order_number} advanced from {order.status.upper()} to {new_status.upper()}'
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f'Order {order.order_number} cannot be advanced from {order.status.upper()}'
                )
            )

    def show_order_status(self):
        """Show current order status overview"""
        orders = Order.objects.all().order_by('-created_at')
        
        if not orders:
            self.stdout.write(self.style.WARNING('No orders found'))
            return

        self.stdout.write(self.style.SUCCESS('\n=== ORDER STATUS OVERVIEW ===\n'))
        
        # Count by status
        status_counts = {}
        for order in orders:
            status_counts[order.status] = status_counts.get(order.status, 0) + 1
        
        for status, count in status_counts.items():
            self.stdout.write(f'{status.upper()}: {count} orders')
        
        self.stdout.write(f'\nTotal Orders: {orders.count()}\n')
        
        # Show recent orders
        self.stdout.write(self.style.SUCCESS('=== RECENT ORDERS ===\n'))
        for order in orders[:10]:
            age = timezone.now() - order.updated_at
            self.stdout.write(
                f'{order.order_number} | {order.status.upper()} | '
                f'${order.total_amount} | Updated {age.days}d {age.seconds//3600}h ago'
            )
        
        self.stdout.write(self.style.SUCCESS('\n=== USAGE ==='))
        self.stdout.write('python manage.py process_orders --auto    # Auto-process all orders')
        self.stdout.write('python manage.py process_orders --order-id=123    # Process specific order')
