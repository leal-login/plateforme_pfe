from django.urls import path
from . import views

urlpatterns = [
    # Accueil
    path('', views.home, name='home'),

    # Auth
    path('auth/inscription/', views.inscription, name='inscription'),
    path('auth/login/', views.connexion, name='login'),
    path('auth/logout/', views.deconnexion, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Projets
    path('projets/', views.liste_projets, name='liste_projets'),
    path('projets/nouveau/', views.creer_projet, name='creer_projet'),
    path('projets/<int:pk>/', views.detail_projet, name='detail_projet'),
    path('projets/<int:pk>/modifier/', views.modifier_projet, name='modifier_projet'),
    path('projets/<int:pk>/supprimer/', views.supprimer_projet, name='supprimer_projet'),

    # Candidatures
    path('projets/<int:pk>/postuler/', views.postuler, name='postuler'),
    path('candidatures/<int:pk>/<str:action>/', views.gerer_candidature, name='gerer_candidature'),
]
