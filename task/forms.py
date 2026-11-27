from django import forms
from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task

        fields = ['title', 'description', 'status']

        labels = {
            'title': 'Название задачи',
            'description': 'Описание',
            'status': 'Статус',
        }

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Например, подготовить отчёт',
                'maxlength': 150,
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 5, 'placeholder': 'Подробности задачи...'
            }),
            
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('Название не может быть пустым.')
        if len(title) > 150:
            raise forms.ValidationError('Название не может быть длиннее 150 символов.')
        return title
