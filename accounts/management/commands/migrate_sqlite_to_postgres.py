import io
import json
import tempfile
from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command
from django.conf import settings


EXCLUDES = [
    'contenttypes',
    'auth.permission',
    'admin.logentry',
    'sessions.session',
]


class Command(BaseCommand):
    help = (
        'Migrate data from the legacy SQLite database to the default PostgreSQL database. '
        'By default this will flush the target DB before loading.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--mode',
            choices=['replace'],
            default='replace',
            help='replace: flush target then load all data from sqlite',
        )

    def handle(self, *args, **options):
        if 'legacy_sqlite' not in settings.DATABASES:
            raise CommandError("'legacy_sqlite' database alias is not configured in settings.DATABASES")

        if settings.DATABASES['default']['ENGINE'] != 'django.db.backends.postgresql':
            raise CommandError('Default database must be PostgreSQL before running this command.')

        mode = options['mode']

        self.stdout.write(self.style.WARNING('Running migrations on target (PostgreSQL)...'))
        call_command('migrate', database='default')

        if mode == 'replace':
            self.stdout.write(self.style.WARNING('Flushing target database (this removes all data)...'))
            call_command('flush', database='default', interactive=False)

        self.stdout.write(self.style.WARNING('Exporting data from legacy SQLite...'))
        out = io.StringIO()
        dump_args = ['dumpdata', '--natural-primary', '--natural-foreign', '--indent=2', '--database=legacy_sqlite']
        for ex in EXCLUDES:
            dump_args.append(f'--exclude={ex}')
        call_command(*dump_args, stdout=out)
        data_str = out.getvalue()

        # Basic sanity check to avoid loading empty dumps accidentally
        try:
            parsed = json.loads(data_str)
            if not parsed:
                raise CommandError('Dump from legacy SQLite is empty. Aborting to avoid wiping target.')
        except json.JSONDecodeError as e:
            raise CommandError(f'Failed to parse dumpdata JSON: {e}')

        self.stdout.write(self.style.WARNING('Importing data into PostgreSQL...'))
        with tempfile.NamedTemporaryFile('w+', suffix='.json', delete=False) as tmp:
            tmp.write(data_str)
            tmp.flush()
            call_command('loaddata', tmp.name, database='default')

        self.stdout.write(self.style.SUCCESS('Migration from SQLite to PostgreSQL completed successfully.'))
