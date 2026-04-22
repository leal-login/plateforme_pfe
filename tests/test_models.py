"""Tests unitaires — modèles."""
from django.test import TestCase
from projets.models import User, Project, Application


class TestUser(TestCase):
    def test_role_properties(self):
        student = User(username='s', role='student')
        teacher = User(username='t', role='teacher')
        self.assertTrue(student.is_student)
        self.assertFalse(student.is_teacher)
        self.assertTrue(teacher.is_teacher)

    def test_str_representation(self):
        u = User(username='alice', first_name='Alice', last_name='Dupont', role='student')
        self.assertIn('Alice', str(u))


class TestProject(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user('prof', password='pw', role='teacher')
        self.project = Project.objects.create(
            title='Test projet', description='Description test',
            teacher=self.teacher, max_students=2
        )

    def test_default_status_is_open(self):
        self.assertEqual(self.project.status, 'open')

    def test_not_full_initially(self):
        self.assertFalse(self.project.is_full)

    def test_is_full_when_max_reached(self):
        s1 = User.objects.create_user('s1', password='pw', role='student')
        s2 = User.objects.create_user('s2', password='pw', role='student')
        Application.objects.create(student=s1, project=self.project, motivation='x'*50, status='accepted')
        Application.objects.create(student=s2, project=self.project, motivation='x'*50, status='accepted')
        self.assertTrue(self.project.is_full)


class TestApplication(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user('prof2', password='pw', role='teacher')
        self.student = User.objects.create_user('etu', password='pw', role='student')
        self.project = Project.objects.create(
            title='Projet test', description='Desc', teacher=self.teacher
        )

    def test_default_status_pending(self):
        app = Application.objects.create(
            student=self.student, project=self.project,
            motivation='Motivation suffisamment longue pour le test'
        )
        self.assertEqual(app.status, 'pending')
