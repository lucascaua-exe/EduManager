from datetime import date

from django import forms

from academic.models import Matricula

from .models import Avaliacao


class AvaliacaoForm(forms.ModelForm):
    class Meta:
        model = Avaliacao
        fields = ('matricula', 'tipo', 'titulo', 'nota', 'peso', 'data_avaliacao')
        widgets = {
            'matricula': forms.Select(attrs={'class': 'form-select professor-field'}),
            'tipo': forms.Select(attrs={'class': 'form-select professor-field'}),
            'titulo': forms.TextInput(attrs={
                'class': 'form-control professor-field',
                'placeholder': 'Ex: Prova 1, Trabalho final',
            }),
            'nota': forms.NumberInput(attrs={
                'class': 'form-control professor-field',
                'step': '0.01',
                'min': '0',
                'max': '10',
                'placeholder': '0,00',
            }),
            'peso': forms.NumberInput(attrs={
                'class': 'form-control professor-field',
                'step': '0.1',
                'min': '0.1',
                'max': '5',
                'placeholder': '1,0',
            }),
            'data_avaliacao': forms.DateInput(attrs={'class': 'form-control professor-field', 'type': 'date'}),
        }


class FrequenciaLoteForm(forms.Form):
    data_aula = forms.DateField(
        label='Data da aula',
        widget=forms.DateInput(attrs={'class': 'form-control professor-field', 'type': 'date'}),
        initial=date.today,
    )

    def __init__(self, *args, matriculas=None, **kwargs):
        super().__init__(*args, **kwargs)
        if matriculas:
            for matricula in matriculas:
                self.fields[f'presente_{matricula.pk}'] = forms.BooleanField(
                    label=matricula.aluno.get_full_name(),
                    required=False,
                    initial=True,
                    widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
                )
