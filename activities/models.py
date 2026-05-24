from django.db import models
from django.contrib.auth.models import User

YEAR_CHOICES = [(1, '1° Ano'), (2, '2° Ano'), (3, '3° Ano')]

CATEGORY_CHOICES = [
    ('esportes',         'Esportes e Atletismo'),
    ('olimpiadas',       'Olimpíadas e Desafios'),
    ('estudos',          'Cursos e Estudos Avançados'),
    ('monitoria',        'Monitoria e Ensino'),
    ('pesquisa',         'Pesquisa e Científica'),
    ('artes',            'Artes, Cultura e Eventos'),
    ('social',           'Ações Sociais e Grêmio'),
    ('competicoes',      'Competições Técnicas'),
]


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', null=True, blank=True)
    name = models.CharField('Nome', max_length=100, default='Estudante')
    school = models.CharField('Escola', max_length=200, blank=True)
    current_year = models.IntegerField('Ano Atual', default=1, choices=YEAR_CHOICES)
    conquest_mode = models.BooleanField('Modo Conquista', default=True)

    # RPG System
    level = models.IntegerField('Nível', default=1)
    xp = models.IntegerField('XP Total', default=0)
    str_stat = models.IntegerField('Força (STR)', default=0)
    int_stat = models.IntegerField('Inteligência (INT)', default=0)
    wis_stat = models.IntegerField('Sabedoria (WIS)', default=0)
    cha_stat = models.IntegerField('Carisma (CHA)', default=0)
    kar_stat = models.IntegerField('Karma (KAR)', default=0)
    role = models.CharField('Classe', max_length=50, default='Novato')

    class Meta:
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfil'

    def __str__(self):
        return self.name


class Activity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities', null=True, blank=True)
    title = models.CharField('Título', max_length=200)
    category = models.CharField('Categoria', max_length=50, choices=CATEGORY_CHOICES)
    year = models.IntegerField('Ano Letivo', choices=YEAR_CHOICES)
    hours = models.DecimalField('Horas', max_digits=6, decimal_places=1)
    phases = models.IntegerField('Fases (Olimpíadas)', null=True, blank=True)
    date = models.DateField('Data', null=True, blank=True)
    description = models.TextField('Descrição', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Atividade'
        verbose_name_plural = 'Atividades'

    def __str__(self):
        return f'{self.title} ({self.hours}h)'

    @property
    def category_data(self):
        from .data import CATEGORY_MAP
        return CATEGORY_MAP.get(self.category, {'name': self.category, 'icon': '📌', 'color': '#6b7280'})

    @property
    def xp(self):
        return int(float(self.hours) * 10)

    @property
    def doc_count(self):
        return self.documents.count()


class ActivityDocument(models.Model):
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='documents')
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='documents/%Y/%m/')
    file_type = models.CharField(max_length=100, blank=True)
    file_size = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Documento'
        verbose_name_plural = 'Documentos'

    def __str__(self):
        return self.name

    @property
    def size_display(self):
        b = self.file_size
        if b < 1024:
            return f'{b} B'
        if b < 1_048_576:
            return f'{b / 1024:.1f} KB'
        return f'{b / 1_048_576:.1f} MB'

    @property
    def icon(self):
        t = self.file_type.lower()
        if 'pdf' in t:
            return '📄'
        if 'image' in t:
            return '🖼️'
        if 'word' in t or 'document' in t:
            return '📝'
        if 'sheet' in t or 'excel' in t:
            return '📊'
        return '📎'


class UnlockedAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='unlocked_achievements', null=True, blank=True)
    achievement_id = models.CharField(max_length=50)
    unlocked_at = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = 'Conquista'
        verbose_name_plural = 'Conquistas'

    def __str__(self):
        return self.achievement_id
