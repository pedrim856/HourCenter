from django.db.models import Sum
from .data import TOTAL_GOAL


def global_context(request):
    try:
        from .models import Activity, UserProfile, UnlockedAchievement
        from .data import ACHIEVEMENT_DEFS

        profile, _ = UserProfile.objects.get_or_create(
            pk=1, defaults={'name': '', 'current_year': 1}
        )
        total = float(Activity.objects.aggregate(Sum('hours'))['hours__sum'] or 0)
        unlocked_count = UnlockedAchievement.objects.count()

        return {
            'profile': profile,
            'total_hours': total,
            'total_goal': TOTAL_GOAL,
            'unlocked_count': unlocked_count,
            'achievement_total': len(ACHIEVEMENT_DEFS),
        }
    except Exception:
        return {
            'profile': None,
            'total_hours': 0,
            'total_goal': TOTAL_GOAL,
            'unlocked_count': 0,
            'achievement_total': 0,
        }
