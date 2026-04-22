"""Tests d'intégration — vues et routes."""
from django.test import TestCase
from django.urls import reverse
from projets.models import User, Project, Application


class TestAuthViews(TestCase):
    def test_inscription_page_loads(self):
        r = self.client.get(reverse('inscription'))
        self.assertEqual(r.status_code, 200)

    def test_login_page_loads(self):
        r = self.client.get(reverse('login'))
        self.assertEqual(r.status_code, 200)

    def test_dashboard_requires_login(self):
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('/auth/login/', r['Location'])

    def test_inscription_creates_user(self):
        self.client.post(reverse('inscription'), {
            'username': 'newuser', 'first_name': 'Jean', 'last_name': 'Test',
            'email': 'new@test.fr', 'role': 'student',
            'password1': 'TestPass@123', 'password2': 'TestPass@123',
        })
        self.assertTrue(User.objects.filter(username='newuser').exists())


class TestProjectViews(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user('prof', password='pw', role='teacher', first_name='Paul')
        self.student = User.objects.create_user('etu', password='pw', role='student', first_name='Alice')
        self.project = Project.objects.create(
            title='Projet visible', description='Description', teacher=self.teacher
        )

    def test_project_list_public(self):
        r = self.client.get(reverse('liste_projets'))
        self.assertEqual(r.status_code, 200)

    def test_project_detail_public(self):
        r = self.client.get(reverse('detail_projet', args=[self.project.pk]))
        self.assertEqual(r.status_code, 200)

    def test_student_cannot_access_create_project(self):
        self.client.login(username='etu', password='pw')
        r = self.client.get(reverse('creer_projet'))
        self.assertEqual(r.status_code, 302)

    def test_teacher_can_create_project(self):
        self.client.login(username='prof', password='pw')
        self.client.post(reverse('creer_projet'), {
            'title': 'Nouveau projet', 'description': 'Description longue.',
            'domain': 'informatique', 'max_students': 1, 'status': 'open',
        })
        self.assertTrue(Project.objects.filter(title='Nouveau projet').exists())


class TestApplicationViews(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user('prof3', password='pw', role='teacher')
        self.student = User.objects.create_user('etu2', password='pw', role='student')
        self.project = Project.objects.create(
            title='Projet candidature', description='Test',
            teacher=self.teacher, status='open'
        )

    def test_student_can_apply(self):
        self.client.login(username='etu2', password='pw')
        self.client.post(reverse('postuler', args=[self.project.pk]), {
            'motivation': 'Je suis très motivé par ce projet car il correspond exactement à mes aspirations.'
        })
        self.assertTrue(Application.objects.filter(student=self.student, project=self.project).exists())

    def test_teacher_can_accept_application(self):
        app = Application.objects.create(
            student=self.student, project=self.project, motivation='Motivation test suffisante'
        )
        self.client.login(username='prof3', password='pw')
        self.client.get(reverse('gerer_candidature', args=[app.pk, 'accept']))
        app.refresh_from_db()
        self.assertEqual(app.status, 'accepted')

    def test_teacher_can_reject_application(self):
        app = Application.objects.create(
            student=self.student, project=self.project, motivation='Motivation test suffisante'
        )
        self.client.login(username='prof3', password='pw')
        self.client.get(reverse('gerer_candidature', args=[app.pk, 'reject']))
        app.refresh_from_db()
        self.assertEqual(app.status, 'rejected')
