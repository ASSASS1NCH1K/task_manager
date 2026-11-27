from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Task

User = get_user_model()


class TaskManagerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice', password='StrongPass123!')
        self.other = User.objects.create_user(username='bob', password='StrongPass123!')
        self.task = Task.objects.create(owner=self.user, title='Моя задача')

    def test_list_redirects_without_login(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('tasks:list')}")

    def test_list_only_shows_current_users_tasks(self):
        Task.objects.create(owner=self.other, title='Чужая задача')
        self.client.login(username='alice', password='StrongPass123!')

        response = self.client.get(reverse('tasks:list'))

        self.assertContains(response, 'Моя задача')
        self.assertNotContains(response, 'Чужая задача')

    def test_pagination_is_five_items(self):
        for number in range(7):
            Task.objects.create(owner=self.user, title=f'Задача {number}')

        self.client.login(username='alice', password='StrongPass123!')

        response = self.client.get(reverse('tasks:list'))

        self.assertEqual(len(response.context['tasks']), 5)
        self.assertTrue(response.context['is_paginated'])

    def test_create_task_through_form(self):
        self.client.login(username='alice', password='StrongPass123!')

        response = self.client.post(reverse('tasks:create'), {
            'title': 'Новая работа', 'description': 'Описание', 'status': 'todo'
        })

        self.assertRedirects(response, reverse('tasks:list'))
        task = Task.objects.get(title='Новая работа')
        self.assertEqual(task.owner, self.user)

    def test_invalid_form_is_rejected(self):
        self.client.login(username='alice', password='StrongPass123!')

        response = self.client.post(reverse('tasks:create'), {
            'title': '   ', 'description': '', 'status': 'todo'
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(owner=self.user, title='').exists())

    def test_cannot_edit_or_delete_another_users_task(self):
        self.client.login(username='bob', password='StrongPass123!')

        edit = self.client.post(reverse('tasks:update', args=[self.task.pk]), {
            'title': 'Подмена', 'description': '', 'status': 'done'
        })

        delete = self.client.post(reverse('tasks:delete', args=[self.task.pk]))

        self.assertEqual(edit.status_code, 404)
        self.assertEqual(delete.status_code, 404)

        self.task.refresh_from_db()
        
        self.assertEqual(self.task.title, 'Моя задача')
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())
