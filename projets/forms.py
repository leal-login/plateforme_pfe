from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Project, Application


class InscriptionForm(UserCreationForm):
    """Formulaire d'inscription avec sélection du rôle."""
    email = forms.EmailField(required=True, label="Adresse email")
    first_name = forms.CharField(max_length=50, required=True, label="Prénom")
    last_name = forms.CharField(max_length=50, required=True, label="Nom")
    role = forms.ChoiceField(
        choices=[('student', 'Étudiant'), ('teacher', 'Enseignant')],
        label="Rôle",
        widget=forms.RadioSelect
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class ConnexionForm(AuthenticationForm):
    """Formulaire de connexion personnalisé."""
    username = forms.CharField(label="Nom d'utilisateur")
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)


class ProjetForm(forms.ModelForm):
    """Formulaire création/modification d'un projet."""
    class Meta:
        model = Project
        fields = ('title', 'description', 'domain', 'max_students', 'status')
        labels = {
            'title': 'Titre du projet',
            'description': 'Description',
            'domain': 'Domaine',
            'max_students': 'Nombre max. d\'étudiants',
            'status': 'Statut',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class CandidatureForm(forms.ModelForm):
    """Formulaire de candidature étudiant."""
    class Meta:
        model = Application
        fields = ('motivation',)
        labels = {'motivation': 'Lettre de motivation'}
        widgets = {
            'motivation': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Expliquez pourquoi ce projet vous intéresse et quelles compétences vous apportez...'
            }),
        }

    def clean_motivation(self):
        motivation = self.cleaned_data.get('motivation', '').strip()
        if len(motivation) < 50:
            raise forms.ValidationError("Votre motivation doit contenir au moins 50 caractères.")
        return motivation
