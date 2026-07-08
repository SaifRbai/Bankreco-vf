from django.db import models


class BankProduct(models.Model):
    TYPE_CHOICES = [
        ('epargne', 'Épargne'),
        ('credit', 'Crédit'),
        ('assurance', 'Assurance'),
        ('investissement', 'Investissement'),
        ('retraite', 'Retraite'),
    ]

    # Storing translations as JSON: {"fr": "...", "en": "...", "ar": "..."}
    nom = models.JSONField(default=dict)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    taux_interet = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    conditions = models.JSONField(default=dict)
    cible_profil = models.JSONField(default=dict)
    description = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Produit Bancaire"
        verbose_name_plural = "Produits Bancaires"
        ordering = ['id']

    def __str__(self):
        return f"{self.nom.get('fr', 'No name')} ({self.get_type_display()})"
