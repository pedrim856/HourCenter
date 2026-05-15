from django import forms
from .models import Activity, UserProfile, YEAR_CHOICES
from .data import CATEGORIES

CATEGORY_CHOICES_FORM = [('', 'Selecione uma categoria...')] + [
    (c['id'], f"{c['icon']} {c['name']}") for c in CATEGORIES
]


class ActivityForm(forms.ModelForm):
    category = forms.ChoiceField(choices=CATEGORY_CHOICES_FORM, label='Categoria')
    year = forms.ChoiceField(choices=YEAR_CHOICES, label='Ano Letivo')
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=False,
        label='Data',
    )
    hours = forms.DecimalField(
        max_digits=6, decimal_places=1, min_value=0.5,
        required=False, label='Horas',
    )
    phases = forms.IntegerField(
        min_value=1, max_value=20,
        required=False, label='Fases Aprovadas',
    )

    class Meta:
        model = Activity
        fields = ['title', 'category', 'year', 'hours', 'phases', 'date', 'description']
        labels = {
            'title': 'Título da Atividade',
            'description': 'Descrição',
        }

    def clean(self):
        cleaned = super().clean()
        category = cleaned.get('category')
        hours = cleaned.get('hours')
        phases = cleaned.get('phases')

        if category == 'olimpiadas':
            if not phases:
                raise forms.ValidationError('Informe o número de fases para olimpíadas.')
            cleaned['hours'] = phases * 6
        else:
            if not hours:
                raise forms.ValidationError('Informe o número de horas.')

        return cleaned


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['name', 'school', 'current_year']
        labels = {
            'name': 'Seu Nome',
            'school': 'Escola / Instituição',
            'current_year': 'Ano Letivo Atual',
        }
