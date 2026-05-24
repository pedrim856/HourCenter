from django.db.models import Sum, Count
from .data import ACHIEVEMENT_DEFS, CATEGORY_MAP

def get_total_hours(user):
    from .models import Activity
    result = Activity.objects.filter(user=user).aggregate(Sum('hours'))['hours__sum']
    return float(result or 0)

def get_category_hours(user, cat_id):
    from .models import Activity
    result = Activity.objects.filter(user=user, category=cat_id).aggregate(Sum('hours'))['hours__sum']
    return float(result or 0)

def get_category_year_hours(user, cat_id, year):
    from .models import Activity
    result = Activity.objects.filter(user=user, category=cat_id, year=year).aggregate(Sum('hours'))['hours__sum']
    return float(result or 0)

def check_condition(user, ach_id):
    from .models import Activity
    total = get_total_hours(user)

    conditions = {
        'first-step': lambda: Activity.objects.filter(user=user).exists(),
        'quarter':    lambda: total >= 30,
        'halfway':    lambda: total >= 60,
        'almost':     lambda: total >= 90,
        'graduate':   lambda: total >= 120,
        'beyond':     lambda: total >= 150,
        'dedicated':  lambda: total >= 200,
        'legend':     lambda: total >= 300,
        'olympic':    lambda: Activity.objects.filter(user=user, category='olimpiadas').count() >= 3,
        'researcher': lambda: get_category_hours(user, 'pesquisa') >= 20,
        'speaker':    lambda: Activity.objects.filter(user=user, category='artes').count() >= 10,
        'complete':   lambda: Activity.objects.filter(user=user).values('category').distinct().count() >= 5,
        'documented': lambda: Activity.objects.filter(user=user).annotate(
            ndocs=Count('documents')
        ).filter(ndocs__gt=0).count() >= 5,
        'year-max':   lambda: any(
            get_category_year_hours(user, 'estudos', y) >= 40 for y in [1, 2, 3]
        ),
        'hacker':     lambda: Activity.objects.filter(user=user, category='competicoes').exists(),
    }

    checker = conditions.get(ach_id)
    if checker:
        try:
            return checker()
        except Exception:
            return False
    return False

def update_rpg_stats(user, profile):
    from .models import Activity
    
    activities = Activity.objects.filter(user=user)
    
    total_xp = 0
    stats = {'str': 0, 'int': 0, 'wis': 0, 'cha': 0, 'kar': 0}
    
    for act in activities:
        hours = float(act.hours)
        total_xp += int(hours * 10)
        
        cat_info = CATEGORY_MAP.get(act.category)
        if cat_info and 'stat' in cat_info:
            stats[cat_info['stat']] += int(hours)
            
    profile.xp = total_xp
    profile.level = max(1, int(total_xp / 100) + 1)
    profile.str_stat = stats['str']
    profile.int_stat = stats['int']
    profile.wis_stat = stats['wis']
    profile.cha_stat = stats['cha']
    profile.kar_stat = stats['kar']
    
    # Determine role based on highest stat
    highest_stat = max(stats, key=stats.get) if any(stats.values()) else None
    
    roles = {
        'str': 'O Atleta',
        'int': 'O Gênio',
        'wis': 'O Sábio',
        'cha': 'O Artista',
        'kar': 'O Herói'
    }
    
    if highest_stat and stats[highest_stat] > 0:
        profile.role = roles.get(highest_stat, 'Aventureiro')
    else:
        profile.role = 'Novato'

    profile.save()

def check_achievements(user, profile):
    from .models import UnlockedAchievement
    newly_unlocked = []

    # Update RPG Stats first
    update_rpg_stats(user, profile)

    for ach in ACHIEVEMENT_DEFS:
        if not UnlockedAchievement.objects.filter(user=user, achievement_id=ach['id']).exists():
            if check_condition(user, ach['id']):
                UnlockedAchievement.objects.create(user=user, achievement_id=ach['id'])
                newly_unlocked.append(ach)

    total = get_total_hours(user)
    
    # Logic requested by user: Re-evaluate conquest mode
    if total >= 120:
        if not profile.conquest_mode:
            profile.conquest_mode = True
            profile.save(update_fields=['conquest_mode'])
    
    return newly_unlocked

def get_achievement_progress(user, ach_id):
    from .models import Activity
    total = get_total_hours(user)

    hour_goals = {
        'quarter': 30, 'halfway': 60, 'almost': 90,
        'graduate': 120, 'beyond': 150, 'dedicated': 200, 'legend': 300,
    }
    if ach_id in hour_goals:
        goal = hour_goals[ach_id]
        return {'pct': min(100, (total / goal) * 100), 'label': f'{total:.1f}h / {goal}h'}

    if ach_id == 'complete':
        n = Activity.objects.filter(user=user).values('category').distinct().count()
        return {'pct': min(100, (n / 5) * 100), 'label': f'{n}/5 categorias'}

    if ach_id == 'documented':
        n = Activity.objects.filter(user=user).annotate(ndocs=Count('documents')).filter(ndocs__gt=0).count()
        return {'pct': min(100, (n / 5) * 100), 'label': f'{n}/5 atividades com doc'}

    if ach_id == 'olympic':
        n = Activity.objects.filter(user=user, category='olimpiadas').count()
        return {'pct': min(100, (n / 3) * 100), 'label': f'{n}/3 fases'}

    if ach_id == 'speaker':
        n = Activity.objects.filter(user=user, category='artes').count()
        return {'pct': min(100, (n / 10) * 100), 'label': f'{n}/10 eventos'}

    if ach_id == 'researcher':
        h = get_category_hours(user, 'pesquisa')
        return {'pct': min(100, (h / 20) * 100), 'label': f'{h:.1f}/20h'}

    return None
