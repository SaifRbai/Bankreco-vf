from django.db import models


NEED_CHOICES = [
    ('investissement', 'Investissement'),
    ('trésorerie', 'Trésorerie'),
    ('équipement', 'Équipement'),
    ('immobilier', 'Immobilier'),
    ('export', 'Export'),
]


class Sector(models.Model):
    name = models.JSONField(default=dict)
    description = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Secteur d'activité"
        verbose_name_plural = "Secteurs d'activité"
        ordering = ['id']

    def __str__(self):
        return self.name.get('fr', 'No name')


class CreditOffer(models.Model):
    title = models.JSONField(default=dict)
    description = models.JSONField(default=dict)
    min_amount = models.DecimalField(max_digits=14, decimal_places=2)
    max_amount = models.DecimalField(max_digits=14, decimal_places=2)
    min_duration_months = models.IntegerField()
    max_duration_months = models.IntegerField()
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    target_need = models.CharField(max_length=20, choices=NEED_CHOICES)
    min_company_age_years = models.IntegerField(default=0)
    target_client_type = models.CharField(
        max_length=20,
        choices=[('individual', 'Particulier'), ('corporate', 'Société')],
        default='individual'
    )
    sectors = models.ManyToManyField(Sector, through='OfferSector', related_name='offers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Offre de crédit'
        verbose_name_plural = 'Offres de crédit'
        ordering = ['id']

    def __str__(self):
        return self.title.get('fr', 'No title')


class OfferSector(models.Model):
    offer = models.ForeignKey(CreditOffer, on_delete=models.CASCADE, related_name='offer_sectors')
    sector = models.ForeignKey(Sector, on_delete=models.CASCADE, related_name='offer_sectors')

    class Meta:
        unique_together = ('offer', 'sector')
        verbose_name = 'Secteur de l\'offre'
        verbose_name_plural = 'Secteurs des offres'

    def __str__(self):
        return f'{self.offer} — {self.sector}'


class CreditApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('approved', 'Approuvé'),
        ('rejected', 'Refusé'),
    ]

    # FK to Client uses string reference to avoid circular import
    company = models.ForeignKey(
        'accounts.Client',
        on_delete=models.CASCADE,
        related_name='credit_applications',
    )
    offer = models.ForeignKey(CreditOffer, on_delete=models.CASCADE, related_name='applications')
    requested_amount = models.DecimalField(max_digits=14, decimal_places=2)
    requested_duration_months = models.IntegerField()
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Demande de crédit'
        verbose_name_plural = 'Demandes de crédit'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.company} → {self.offer} ({self.get_status_display()})'
