from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0006_user_temp_password_expires_at'),
        ('credits', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='client',
            name='sector',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='clients',
                to='credits.sector',
            ),
        ),
        migrations.AddField(
            model_name='client',
            name='company_age_years',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='client',
            name='annual_revenue',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True),
        ),
        migrations.AddField(
            model_name='client',
            name='employee_count',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='client',
            name='primary_need',
            field=models.CharField(
                blank=True,
                choices=[
                    ('investissement', 'Investissement'),
                    ('trésorerie', 'Trésorerie'),
                    ('équipement', 'Équipement'),
                    ('immobilier', 'Immobilier'),
                    ('export', 'Export'),
                ],
                max_length=20,
                null=True,
            ),
        ),
    ]
