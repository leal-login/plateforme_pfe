import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone

from .models import User, Project, Application
from .forms import InscriptionForm, ConnexionForm, ProjetForm, CandidatureForm
from .decorators import teacher_required, student_required

logger = logging.getLogger(__name__)


# ─── Accueil ──────────────────────────────────────────────────────────────────

def home(request):
    """Page d'accueil publique avec projets récents."""
    projets_recents = Project.objects.filter(status='open').select_related('teacher')[:6]
    total_projets = Project.objects.filter(status='open').count()
    total_etudiants = User.objects.filter(role='student').count()
    total_enseignants = User.objects.filter(role='teacher').count()
    total_candidatures = Application.objects.count() 
    return render(request, 'projets/home.html', {
        'projets_recents': projets_recents,
        'total_projets': total_projets,
        'total_etudiants': total_etudiants,
        'total_enseignants': total_enseignants,
        'total_candidatures': total_candidatures,
    })


# ─── Authentification ─────────────────────────────────────────────────────────

def inscription(request):
    """Inscription d'un nouvel utilisateur."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logger.info(f"Nouvel utilisateur inscrit : {user.username} ({user.role})")
            messages.success(request, f"Bienvenue {user.first_name} ! Votre compte a été créé.")
            return redirect('dashboard')
    else:
        form = InscriptionForm()
    return render(request, 'projets/auth/inscription.html', {'form': form})


def connexion(request):
    """Connexion d'un utilisateur existant."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            logger.info(f"Connexion : {user.username}")
            messages.success(request, f"Bon retour, {user.first_name or user.username} !")
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, "Identifiants incorrects. Veuillez réessayer.")
    else:
        form = ConnexionForm()
    return render(request, 'projets/auth/connexion.html', {'form': form})


@login_required
def deconnexion(request):
    """Déconnexion sécurisée."""
    logout(request)
    messages.info(request, "Vous avez été déconnecté(e).")
    return redirect('home')


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    """Tableau de bord selon le rôle de l'utilisateur."""
    user = request.user
    context = {'user': user}

    if user.is_teacher or user.is_admin_user:
        mes_projets = Project.objects.filter(teacher=user).annotate(
            nb_candidatures=Count('applications'),
            nb_acceptees=Count('applications', filter=Q(applications__status='accepted'))
        )
        context.update({
            'mes_projets': mes_projets,
            'total_projets': mes_projets.count(),
            'total_ouverts': mes_projets.filter(status='open').count(),
            'total_candidatures': Application.objects.filter(project__teacher=user).count(),
            'candidatures_attente': Application.objects.filter(
                project__teacher=user, status='pending'
            ).select_related('student', 'project')[:5],
        })

    elif user.is_student:
        mes_candidatures = Application.objects.filter(student=user).select_related('project', 'project__teacher')
        context.update({
            'mes_candidatures': mes_candidatures,
            'total_candidatures': mes_candidatures.count(),
            'acceptees': mes_candidatures.filter(status='accepted').count(),
            'en_attente': mes_candidatures.filter(status='pending').count(),
            'refusees': mes_candidatures.filter(status='rejected').count(),
            'projets_ouverts': Project.objects.filter(status='open').count(),
        })

    return render(request, 'projets/dashboard/index.html', context)


# ─── Projets ──────────────────────────────────────────────────────────────────

def liste_projets(request):
    """Liste publique des projets avec recherche et filtrage."""
    queryset = Project.objects.filter(status='open').select_related('teacher')

    # Recherche
    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(Q(title__icontains=q) | Q(description__icontains=q))

    # Filtre domaine
    domaine = request.GET.get('domaine', '')
    if domaine:
        queryset = queryset.filter(domain=domaine)

    # Pagination
    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'projets/projects/liste.html', {
        'page_obj': page_obj,
        'q': q,
        'domaine': domaine,
        'domaines': Project.DOMAIN_CHOICES,
        'total': queryset.count(),
    })


def detail_projet(request, pk):
    """Page de détail d'un projet."""
    projet = get_object_or_404(Project, pk=pk)
    user_candidature = None
    if request.user.is_authenticated and request.user.is_student:
        user_candidature = Application.objects.filter(
            student=request.user, project=projet
        ).first()
    return render(request, 'projets/projects/detail.html', {
        'projet': projet,
        'user_candidature': user_candidature,
        'candidatures': projet.applications.select_related('student').all() if (
            request.user.is_authenticated and request.user.is_teacher
        ) else None,
    })


@login_required
@teacher_required
def creer_projet(request):
    """Création d'un nouveau projet (enseignant)."""
    if request.method == 'POST':
        form = ProjetForm(request.POST)
        if form.is_valid():
            projet = form.save(commit=False)
            projet.teacher = request.user
            projet.save()
            messages.success(request, f"Projet « {projet.title} » créé avec succès !")
            return redirect('detail_projet', pk=projet.pk)
    else:
        form = ProjetForm()
    return render(request, 'projets/projects/form.html', {'form': form, 'action': 'Créer'})


@login_required
@teacher_required
def modifier_projet(request, pk):
    """Modification d'un projet existant."""
    projet = get_object_or_404(Project, pk=pk, teacher=request.user)
    if request.method == 'POST':
        form = ProjetForm(request.POST, instance=projet)
        if form.is_valid():
            form.save()
            messages.success(request, "Projet mis à jour.")
            return redirect('detail_projet', pk=projet.pk)
    else:
        form = ProjetForm(instance=projet)
    return render(request, 'projets/projects/form.html', {'form': form, 'projet': projet, 'action': 'Modifier'})


@login_required
@teacher_required
def supprimer_projet(request, pk):
    """Suppression d'un projet."""
    projet = get_object_or_404(Project, pk=pk, teacher=request.user)
    if request.method == 'POST':
        titre = projet.title
        projet.delete()
        messages.success(request, f"Projet « {titre} » supprimé.")
        return redirect('dashboard')
    return render(request, 'projets/projects/supprimer.html', {'projet': projet})


# ─── Candidatures ─────────────────────────────────────────────────────────────

@login_required
@student_required
def postuler(request, pk):
    """Un étudiant postule à un projet."""
    projet = get_object_or_404(Project, pk=pk, status='open')

    # Vérifications
    if Application.objects.filter(student=request.user, project=projet).exists():
        messages.warning(request, "Vous avez déjà postulé à ce projet.")
        return redirect('detail_projet', pk=pk)
    if projet.is_full:
        messages.error(request, "Ce projet n'accepte plus de candidatures.")
        return redirect('detail_projet', pk=pk)

    if request.method == 'POST':
        form = CandidatureForm(request.POST)
        if form.is_valid():
            candidature = form.save(commit=False)
            candidature.student = request.user
            candidature.project = projet
            candidature.save()
            logger.info(f"Candidature : {request.user.username} → {projet.title}")
            # Notification simulée (log + message flash)
            messages.success(request, f"Candidature envoyée pour « {projet.title} » ! L'enseignant sera notifié.")
            return redirect('dashboard')
    else:
        form = CandidatureForm()
    return render(request, 'projets/applications/postuler.html', {'form': form, 'projet': projet})


@login_required
@teacher_required
def gerer_candidature(request, pk, action):
    """Accepter ou refuser une candidature (enseignant)."""
    candidature = get_object_or_404(Application, pk=pk, project__teacher=request.user)

    if action == 'accept':
        candidature.status = 'accepted'
        candidature.reviewed_at = timezone.now()
        candidature.save()
        # Fermer le projet si complet
        if candidature.project.is_full:
            candidature.project.status = 'closed'
            candidature.project.save()
        messages.success(request, f"Candidature de {candidature.student.get_full_name()} acceptée !")
        logger.info(f"Candidature acceptée : {candidature}")

    elif action == 'reject':
        candidature.status = 'rejected'
        candidature.reviewed_at = timezone.now()
        candidature.save()
        messages.info(request, f"Candidature de {candidature.student.get_full_name()} refusée.")
        logger.info(f"Candidature refusée : {candidature}")

    return redirect('detail_projet', pk=candidature.project.pk)
