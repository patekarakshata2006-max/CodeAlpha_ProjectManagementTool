
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import Project, Task, Comment


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter project name'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Describe your project',
                'rows': 4
            }),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = [
            'title', 'description', 'assigned_to',
            'status', 'priority', 'due_date'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter task title'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Describe the task',
                'rows': 3
            }),
            'due_date': forms.DateInput(attrs={
                'type': 'date'
            }),
        }

    def __init__(self, *args, **kwargs):
        project = kwargs.pop('project', None)
        super().__init__(*args, **kwargs)

        if project:
            self.fields['assigned_to'].queryset = User.objects.filter(
                project_memberships__project=project
            ).distinct()


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'placeholder': 'Write a comment...',
                'rows': 2
            }),
        }
