from django.db.models import Sum, Count
from .data import ACHIEVEMENT_DEFS


def get_total_hours():
    from .models import Activity
    result = Activity.objects.aggregate(Sum('hours'))['hours__sum']
    return float(result or 0)


def get_category_hours(cat_id):
    from .models import Activity
    result = Activity.objects.filter(category=cat_id).aggregate(Sum('hours'))['hours__sum']
    return float(result or 0)


def get_category_year_hours(cat_id, year):
    from .models import Activity
    result = Activity.objects.filter(category=cat_id, year=year).aggregate(Sum('hours'))['hours__sum']
    return float(result or 0)


def check_condition(ach_id):
    from .models import Activity
    total = get_total_hours()

    conditions = {
        'first-step': lambda: Activity.objects.exists(),
        'quarter':    lambda: total >= 30,
        'halfway':    lambda: total >= 60,
        'almost':     lambda: total >= 90,
        'graduate':   lambda: total >= 120,
        'beyond':     lambda: total >= 150,
        'dedicated':  lambda: total >= 200,
        'legend':     lambda: total >= 300,
        'olympic':    lambda: Activity.objects.filter(category='olimpiadas').count() >= 3,
        'researcher': lambda: get_category_hours('pesquisa') >= 20,
        'speaker':    lambda: Activity.objects.filter(category='eventos-palestras').count() >= 10,
        'complete':   lambda: Activity.objects.values('category').distinct().count() >= 5,
        'documented': lambda: Activity.objects.annotate(
            ndocs=Count('documents')
        ).filter(ndocs__gt=0).count() >= 5,
        'year-max':   lambda: any(
            get_category_year_hours('grupos-estudo', y) >= 40 for y in [1, 2, 3]
        ),
        'hacker':     lambda: Activity.objects.filter(category='competicoes').exists(),
    }

    checker = conditions.get(ach_id)
    if checker:
        try:
            return checker()
        except Exception:
            return False
    return False


def check_achievements(profile):
    from .models import UnlockedAchievement
    newly_unlocked = []

    for ach in ACHIEVEMENT_DEFS:
        if not UnlockedAchievement.objects.filter(achievement_id=ach['id']).exists():
            if check_condition(ach['id']):
                UnlockedAchievement.objects.create(achievement_id=ach['id'])
                newly_unlocked.append(ach)

    total = get_total_hours()
    if total >= 120 and not profile.conquest_mode:
        profile.conquest_mode = True
        profile.save(update_fields=['conquest_mode'])

    return newly_unlocked


def get_achievement_progress(ach_id):
    from .models import Activity
    total = get_total_hours()

    hour_goals = {
        'quarter': 30, 'halfway': 60, 'almost': 90,
        'graduate': 120, 'beyond': 150, 'dedicated': 200, 'legend': 300,
    }
    if ach_id in hour_goals:
        goal = hour_goals[ach_id]
        return {'pct': min(100, (total / goal) * 100), 'label': f'{total:.1f}h / {goal}h'}

    if ach_id == 'complete':
        n = Activity.objects.values('category').distinct().count()
        return {'pct': min(100, (n / 5) * 100), 'label': f'{n}/5 categorias'}

    if ach_id == 'documented':
        n = Activity.objects.annotate(ndocs=Count('documents')).filter(ndocs__gt=0).count()
        return {'pct': min(100, (n / 5) * 100), 'label': f'{n}/5 atividades com doc'}

    if ach_id == 'olympic':
        n = Activity.objects.filter(category='olimpiadas').count()
        return {'pct': min(100, (n / 3) * 100), 'label': f'{n}/3 fases'}

    if ach_id == 'speaker':
        n = Activity.objects.filter(category='eventos-palestras').count()
        return {'pct': min(100, (n / 10) * 100), 'label': f'{n}/10 eventos'}

    if ach_id == 'researcher':
        h = get_category_hours('pesquisa')
        return {'pct': min(100, (h / 20) * 100), 'label': f'{h:.1f}/20h'}

    return None
