from django.db import models
from apps.accounts.models import Client


class FinancialProfile(models.Model):
    TOLERANCE_RISQUE = [
        ('low', 'Faible'),
        ('medium', 'Modéré'),
        ('high', 'Élevé'),
    ]

    client = models.OneToOneField(Client, on_delete=models.CASCADE, related_name='financial_profile')
    capacite_epargne = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    charges_mensuelles = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tolerance_risque = models.CharField(max_length=10, choices=TOLERANCE_RISQUE, default='low')
    produits_detenus = models.JSONField(default=list)
    projets = models.JSONField(default=list)
    priorites = models.JSONField(default=list)
    segment = models.ForeignKey(
        'recommendations.ClientSegment', null=True, blank=True, on_delete=models.SET_NULL
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil Financier"
        verbose_name_plural = "Profils Financiers"

    def __str__(self):
        return f"Profil de {self.client.user.username}"
