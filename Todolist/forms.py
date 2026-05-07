from django import forms
from Todolist.models import Task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['task', 'due_date', 'priority']
        widgets = {
            'due_date': forms.DateInput(attrs={
                'type': 'date',   # 🔥 This enables calendar
                'class': 'form-control'
            }),
            'task': forms.TextInput(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_task(self):
        task = self.cleaned_data.get('task', '').strip()

        if not task:
            raise forms.ValidationError("Task cannot be empty!")

        return task