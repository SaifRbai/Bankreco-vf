from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User, Client, BankAdvisor


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}),
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'}),
    )


class CreateUserForm(forms.ModelForm):
    role = forms.ChoiceField(
        choices=[('client', 'Client'), ('advisor', 'Conseiller Bancaire')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Rôle",
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        label="Email",
    )
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Nom d'utilisateur",
    )
    first_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Prénom",
    )
    last_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Nom",
    )
    telephone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Téléphone",
    )
    # Champs conseiller
    matricule = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Matricule",
    )
    branch = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Agence",
    )

    class Meta:
        model = User
        fields = ['email', 'username', 'role']

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get('role')
        if role == 'advisor':
            if not cleaned.get('matricule'):
                self.add_error('matricule', "Le matricule est obligatoire pour un conseiller.")
            if not cleaned.get('branch'):
                self.add_error('branch', "L'agence est obligatoire pour un conseiller.")
        return cleaned


class ChangePasswordForm(forms.Form):
    new_password = forms.CharField(
        label="Nouveau mot de passe",
        min_length=8,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )
    confirm_password = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('new_password')
        p2 = cleaned.get('confirm_password')
        if p1 and p2 and p1 != p2:
            self.add_error('confirm_password', "Les mots de passe ne correspondent pas.")
        return cleaned
