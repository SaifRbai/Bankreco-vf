from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('accounts', '0006_user_temp_password_expires_at'),
    ]

    operations = [
        migrations.CreateModel(
            name='Sector',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100)),
                ('description', models.TextField(blank=True)),
            ],
            options={
                'verbose_name': "Secteur d'activité",
                'verbose_name_plural': "Secteurs d'activité",
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='CreditOffer',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('description', models.TextField()),
                ('min_amount', models.DecimalField(decimal_places=2, max_digits=14)),
                ('max_amount', models.DecimalField(decimal_places=2, max_digits=14)),
                ('min_duration_months', models.IntegerField()),
                ('max_duration_months', models.IntegerField()),
                ('interest_rate', models.DecimalField(decimal_places=2, max_digits=5)),
                ('target_need', models.CharField(choices=[
                    ('investissement', 'Investissement'),
                    ('trésorerie', 'Trésorerie'),
                    ('équipement', 'Équipement'),
                    ('immobilier', 'Immobilier'),
                    ('export', 'Export'),
                ], max_length=20)),
                ('min_company_age_years', models.IntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'verbose_name': 'Offre de crédit',
                'verbose_name_plural': 'Offres de crédit',
                'ordering': ['title'],
            },
        ),
        migrations.CreateModel(
            name='OfferSector',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('offer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='offer_sectors', to='credits.creditoffer')),
                ('sector', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='offer_sectors', to='credits.sector')),
            ],
            options={
                'verbose_name': "Secteur de l'offre",
                'verbose_name_plural': 'Secteurs des offres',
                'unique_together': {('offer', 'sector')},
            },
        ),
        migrations.AddField(
            model_name='creditoffer',
            name='sectors',
            field=models.ManyToManyField(related_name='offers', through='credits.OfferSector', to='credits.Sector'),
        ),
        migrations.CreateModel(
            name='CreditApplication',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('requested_amount', models.DecimalField(decimal_places=2, max_digits=14)),
                ('requested_duration_months', models.IntegerField()),
                ('message', models.TextField(blank=True)),
                ('status', models.CharField(choices=[
                    ('pending', 'En attente'),
                    ('approved', 'Approuvé'),
                    ('rejected', 'Refusé'),
                ], default='pending', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='credit_applications', to='accounts.client')),
                ('offer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='applications', to='credits.creditoffer')),
            ],
            options={
                'verbose_name': 'Demande de crédit',
                'verbose_name_plural': 'Demandes de crédit',
                'ordering': ['-created_at'],
            },
        ),
    ]
