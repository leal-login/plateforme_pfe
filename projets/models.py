from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Utilisateur avec rôle : étudiant, enseignant ou admin."""
    ROLE_CHOICES = [
        ('student', 'Étudiant'),
        ('teacher', 'Enseignant'),
        ('admin', 'Administrateur'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_teacher(self):
        return self.role == 'teacher'

    @property
    def is_admin_user(self):
        return self.role == 'admin'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"


class Project(models.Model):
    """Projet soumis par un enseignant."""
    STATUS_CHOICES = [
        ('open', 'Ouvert'),
        ('closed', 'Fermé'),
        ('completed', 'Terminé'),
    ]
    DOMAIN_CHOICES = [
        ('informatique', 'Informatique'),
        ('mathematiques', 'Mathématiques'),
        ('physique', 'Physique'),
        ('biologie', 'Biologie'),
        ('chimie', 'Chimie'),
        ('economie', 'Économie'),
        ('lettres', 'Lettres & Sciences Humaines'),
        ('autre', 'Autre'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    domain = models.CharField(max_length=50, choices=DOMAIN_CHOICES, default='informatique')
    teacher = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='projects',
        limit_choices_to={'role': 'teacher'}
    )
    max_students = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def accepted_count(self):
        return self.applications.filter(status='accepted').count()

    @property
    def is_full(self):
        return self.accepted_count >= self.max_students

    @property
    def pending_count(self):
        return self.applications.filter(status='pending').count()

    def __str__(self):
        return self.title


class Application(models.Model):
    """Candidature d'un étudiant à un projet."""
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Acceptée'),
        ('rejected', 'Refusée'),
    ]

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='applications',
        limit_choices_to={'role': 'student'}
    )
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name='applications'
    )
    motivation = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(default=timezone.now)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'project')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.student} → {self.project} ({self.get_status_display()})"
