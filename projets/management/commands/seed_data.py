"""Commande pour peupler la base de données avec des données de test."""
from django.core.management.base import BaseCommand
from django.utils import timezone
from projets.models import User, Project, Application


class Command(BaseCommand):
    help = 'Crée des données de test pour la démo'

    def handle(self, *args, **kwargs):
        self.stdout.write("Création des données de test...")

        # Enseignants
        teacher1, _ = User.objects.get_or_create(
            username='teacher',
            defaults={
                'email': 'teacher@univ.fr',
                'first_name': 'Marie',
                'last_name': 'Nguema',
                'role': 'teacher',
                'is_staff': True,
            }
        )
        teacher1.set_password('password123')
        teacher1.save()

        teacher2, _ = User.objects.get_or_create(
            username='prof_nkosi',
            defaults={
                'email': 'nkosi@univ.fr',
                'first_name': 'Paul',
                'last_name': 'Nkosi',
                'role': 'teacher',
            }
        )
        teacher2.set_password('password123')
        teacher2.save()

        # Étudiants
        students = []
        student_data = [
            ('student1', 'student@univ.fr', 'Alice', 'Mbamba'),
            ('student2', 'etudiant2@univ.fr', 'Bob', 'Tchamba'),
            ('student3', 'etudiant3@univ.fr', 'Clara', 'Fotso'),
            ('student4', 'etudiant4@univ.fr', 'David', 'Biya'),
        ]
        for username, email, fname, lname in student_data:
            s, _ = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'first_name': fname, 'last_name': lname, 'role': 'student'}
            )
            s.set_password('password123')
            s.save()
            students.append(s)

        # Admin
        admin, _ = User.objects.get_or_create(
            username='admin_pfe',
            defaults={'email': 'admin@univ.fr', 'first_name': 'Admin', 'last_name': 'Système', 'role': 'admin', 'is_staff': True, 'is_superuser': True}
        )
        admin.set_password('admin123')
        admin.save()

        # Projets
        projets_data = [
            {
                'title': 'Système de détection de fraude par Machine Learning',
                'description': 'Développement d\'un système intelligent capable de détecter les transactions frauduleuses en temps réel. Le projet utilisera des algorithmes de machine learning (Random Forest, XGBoost) sur un dataset de transactions bancaires. L\'étudiant devra implémenter les phases de prétraitement des données, d\'entraînement et de déploiement du modèle.',
                'domain': 'informatique',
                'teacher': teacher1,
                'max_students': 2,
                'status': 'open',
            },
            {
                'title': 'Application mobile de suivi académique',
                'description': 'Conception et développement d\'une application mobile cross-platform (Flutter ou React Native) permettant aux étudiants de suivre leurs notes, absences et emplois du temps. Intégration avec l\'API du système d\'information de l\'université. Une attention particulière sera portée à l\'UX et à l\'accessibilité.',
                'domain': 'informatique',
                'teacher': teacher1,
                'max_students': 1,
                'status': 'open',
            },
            {
                'title': 'Modélisation mathématique de la propagation épidémique',
                'description': 'Étude et implémentation des modèles compartimentaux (SIR, SEIR) pour simuler la propagation de maladies infectieuses. Application aux données épidémiologiques locales. Le projet inclura une interface de visualisation interactive des simulations et une analyse de sensibilité des paramètres.',
                'domain': 'mathematiques',
                'teacher': teacher2,
                'max_students': 2,
                'status': 'open',
            },
            {
                'title': 'Plateforme e-commerce locale — Marché de Douala',
                'description': 'Développement d\'une plateforme web permettant aux commerçants du marché central de Douala de vendre leurs produits en ligne. Technologies : Django REST + React. Le projet inclut la gestion des vendeurs, des produits, des commandes et un système de paiement mobile (Mobile Money).',
                'domain': 'informatique',
                'teacher': teacher1,
                'max_students': 3,
                'status': 'open',
            },
            {
                'title': 'Analyse de la qualité de l\'eau dans le bassin du Wouri',
                'description': 'Étude physico-chimique et bactériologique des eaux du fleuve Wouri et de ses affluents. Collecte d\'échantillons, analyses en laboratoire et modélisation de la dispersion des polluants. Recommandations pour l\'amélioration de la qualité de l\'eau destinée à la consommation.',
                'domain': 'chimie',
                'teacher': teacher2,
                'max_students': 2,
                'status': 'open',
            },
            {
                'title': 'Optimisation logistique par algorithmes évolutionnaires',
                'description': 'Application des algorithmes génétiques et de l\'optimisation par essaim de particules à des problèmes de tournées de véhicules (VRP). Cas d\'étude : optimisation des livraisons pour une entreprise locale de distribution. Implémentation en Python avec benchmarks comparatifs.',
                'domain': 'mathematiques',
                'teacher': teacher2,
                'max_students': 1,
                'status': 'closed',
            },
        ]

        created_projects = []
        for data in projets_data:
            p, created = Project.objects.get_or_create(
                title=data['title'],
                defaults=data
            )
            created_projects.append(p)
            if created:
                self.stdout.write(f"  ✓ Projet : {p.title[:50]}...")

        # Candidatures
        apps_data = [
            (students[0], created_projects[0], 'pending',
             'Je suis passionnée par la science des données et j\'ai suivi plusieurs cours en ligne sur le machine learning. J\'ai réalisé un projet personnel de classification d\'images et je souhaite approfondir mes connaissances en détection d\'anomalies.'),
            (students[1], created_projects[0], 'accepted',
             'Étudiant en 5ème année d\'informatique, j\'ai déjà travaillé sur des projets Python utilisant scikit-learn et TensorFlow. Ce projet correspond parfaitement à mon projet de carrière dans la fintech.'),
            (students[2], created_projects[1], 'pending',
             'Très intéressée par le développement mobile, j\'ai déjà publié une application Flutter sur le Play Store dans le cadre d\'un projet associatif. Je souhaite mettre ces compétences au service de l\'université.'),
            (students[0], created_projects[2], 'accepted',
             'Étudiante en double licence Mathématiques-Informatique, la modélisation mathématique est au cœur de ma formation. J\'ai étudié les équations différentielles et je suis motivée pour appliquer ces outils à des problèmes de santé publique.'),
            (students[3], created_projects[3], 'rejected',
             'Je souhaite développer mes compétences en développement web full-stack. Ce projet me permettrait d\'acquérir une expérience concrète sur une application à impact social réel pour ma communauté.'),
            (students[1], created_projects[4], 'pending',
             'Passionné par les sciences environnementales, je m\'intéresse particulièrement aux problématiques de l\'eau en Afrique centrale. J\'ai des bases solides en chimie analytique et je suis motivé pour contribuer à ce projet.'),
        ]

        for student, project, status, motivation in apps_data:
            app, created = Application.objects.get_or_create(
                student=student,
                project=project,
                defaults={'motivation': motivation, 'status': status}
            )
            if created:
                self.stdout.write(f"  ✓ Candidature : {student.username} → {project.title[:40]}...")

        self.stdout.write(self.style.SUCCESS('\n✅ Données de test créées avec succès !'))
        self.stdout.write('\nComptes de test :')
        self.stdout.write('  Enseignant : teacher / password123')
        self.stdout.write('  Étudiant   : student1 / password123')
        self.stdout.write('  Admin      : admin_pfe / admin123')
