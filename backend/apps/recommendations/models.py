from django.db import models
from apps.accounts.models import Client


class ClientSegment(models.Model):
    label = models.CharField(max_length=100)
    description = models.TextField()
    centroid = models.JSONField(default=dict)

    class Meta:
        verbose_name = "Segment Client"
        verbose_name_plural = "Segments Clients"

    def __str__(self):
        return self.label


class Recommendation(models.Model):
    STATUT_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Acceptée'),
        ('rejected', 'Refusée'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='recommendations')
    product = models.ForeignKey('products.BankProduct', on_delete=models.CASCADE)
    score_relevance = models.FloatField(default=0.0)
    justification = models.TextField()
    date_generation = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')
    date_feedback = models.DateTimeField(null=True, blank=True)
    feedback_comment = models.TextField(blank=True, default='')

    class Meta:
        verbose_name = "Recommandation"
        verbose_name_plural = "Recommandations"
        ordering = ['-score_relevance']

    def __str__(self):
        return f"Rec {self.client.user.username} → {self.product.nom} ({self.score_relevance:.2f})"
