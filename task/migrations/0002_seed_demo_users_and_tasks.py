from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations


def create_demo_data(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))
    Task = apps.get_model('task', 'Task')
    db = schema_editor.connection.alias

    #ДВА СТУДЕНТА И ИХ ПАРОЛИ
    student1, _ = User.objects.using(db).get_or_create(
        username='student1',
        defaults={
            'password': make_password('GG228666'),
            'email': 'student1@example.test',
            'is_active': True,
        }
    )

    student2, _ = User.objects.using(db).get_or_create(
        username='student2',
        defaults={
            'password': make_password('GG228666'),
            'email': 'student2@example.test',
            'is_active': True,
        }
    )
    User.objects.using(db).get_or_create(
            username='GG',
            defaults={
                'password': make_password('GG'),
                'email':'',
                'is_active': True,
                'is_staff': True,
                'is_superuser': True,
            }
    )
            
        

   #ЗАДАЧИ
    tasks = [
        ('Изучить Django', 'todo'),
        ('Сделать проект', 'todo'),
        ('Создать сайт', 'todo'),
        ('Оформить главную страницу', 'todo'),
        ('Проверить формы', 'todo'),
        ('Исправить ошибки', 'todo'),
        ('Создать базу данных', 'in_progress'),
        ('Настроить авторизацию', 'in_progress'),
        ('Проверить фильтры', 'in_progress'),
        ('Написать тесты', 'done'),
        ('Проверить проект', 'done'),
        ('Подготовить отчёт', 'done'),
    ]

    for title, status in tasks:
        Task.objects.using(db).get_or_create(
            owner_id=student1.pk,
            title=title,
            defaults={
                'description': 'Демонстрационная задача',
                'status': status,
            }
        )

    # ДЛЯ ОДНОГО
    Task.objects.using(db).get_or_create(
        owner_id=student2.pk,
        title='Моя первая задача',
        defaults={
            'description': 'Демонстрационная задача второго пользователя',
            'status': 'todo',
        }
    )


class Migration(migrations.Migration):

    dependencies = [
        ('task', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(create_demo_data),
    ]