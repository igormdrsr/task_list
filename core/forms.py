from django import forms
from .models import Category, Task, TaskList

from django.contrib.auth.models import User


class TaskForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple(
            attrs={
                "class": "w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500",
                "id": "category-input",
            }
        ),
    )

    lists = forms.ModelChoiceField(
        queryset=TaskList.objects.all(),
        required=False,
        widget=forms.RadioSelect(
            attrs={
                "class": "cursor-pointer w-5 h-5 sr-only peer",
            }
        ),
    )

    class Meta:
        model = Task
        fields = ["title", "description"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "bg-zinc-800 mt-1 w-full border border-zinc-600 rounded-[.25rem] px-4 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition",
                    "placeholder": "Ex: Comprar ingredientes",
                },
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "mt-1 w-full border border-zinc-600 rounded-[.25rem] bg-zinc-800 px-4 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition",
                    "placeholder": "Descreva a tarefa...",
                    "rows": 3,
                }
            ),
        }

    # Sobrescreve o método __init__ para aceitar um argumento user e filtrar as categorias disponíveis com base no usuário.
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["categories"].queryset = Category.objects.filter(user=user)
            self.fields["lists"].queryset = TaskList.objects.filter(user=user)


class RegisterForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="Usuário",
        widget=forms.TextInput(
            attrs={
                "class": "mt-1 w-full border-2 rounded-xs border-slate-300 px-2 py-1",
                "placeholder": "Digite seu nome de usuário",
                "id": "username-input",
            }
        ),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "mt-1 w-full border-2 rounded-xs border-slate-300 px-2 py-1",
                "placeholder": "Digite sua senha",
                "id": "password-input",
            }
        ),
        label="Senha",
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "mt-1 w-full border-2 rounded-xs border-slate-300 px-2 py-1",
                "placeholder": "Confirme sua senha",
                "id": "confirm-password-input",
            }
        ),
        label="Confirmar senha",
    )

    def clean(self):
        # Validações padrões do Django. Essas validações são feitas  antes de qualquer outro método de limpeza específico, como clean_username ou clean_password.
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError({"password": "As senhas não coincidem."})

        return cleaned_data

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError({"username": "Nome de usuário já existe."})

        return username


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="Usuário",
        widget=forms.TextInput(
            attrs={
                "class": "bg-gray-700 mt-1 w-full border border-gray-600 rounded-[.25rem] px-4 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition",
                "placeholder": "Type your username",
                "id": "username-input",
            }
        ),
    )

    password = forms.CharField(
        min_length=8,
        label="Senha",
        widget=forms.PasswordInput(
            attrs={
                "class": "bg-gray-700 mt-1 w-full border border-gray-600 rounded-[.25rem] px-4 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition",
                "placeholder": "Type your password",
                "id": "password-input",
            }
        ),
    )

class ContactForm(forms.Form):
    subject = forms.CharField(max_length=100)
    message = forms.CharField(widget=forms.Textarea)
    sender = forms.EmailField(initial="foo@example.com")
    cc_myself = forms.BooleanField(required=False)
    user = forms.CharField()