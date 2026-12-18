from django import forms

from .models import Todo


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        # created_at is deliberately excluded so users cannot edit it.
        fields = ["title", "description", "completed"]
        labels = {
            "title": "Title",
            "description": "Description",
            "completed": "Completed",
        }
        help_texts = {
            "title": "Up to 150 characters.",
            "description": "Optional.",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }
        error_messages = {
            "title": {
                "required": "Enter a title for the task.",
                "max_length": "The title can be at most 150 characters.",
            },
        }

    def clean_title(self):
        # CharField already strips whitespace, so a whitespace-only value
        # arrives here as "". This check is explicit on purpose.
        title = (self.cleaned_data.get("title") or "").strip()
        if not title:
            raise forms.ValidationError("The title cannot be blank or only spaces.")
        return title
