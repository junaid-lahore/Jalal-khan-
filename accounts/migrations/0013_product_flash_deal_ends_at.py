from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0009_alter_product_category'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='flash_deal_ends_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
