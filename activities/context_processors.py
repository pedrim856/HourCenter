from django.db.models import Sum
from .data import TOTAL_GOAL


def global_context(request):
    try:
        from .models import Activity, UserProfile, UnlockedAchievement
        from .data import ACHIEVEMENT_DEFS

        if request.user.is_authenticated:
            profile, _ = UserProfile.objects.get_or_create(
                user=request.user, defaults={'name': request.user.get_full_name() or request.user.username, 'current_year': 1}
            )
            total = float(Activity.objects.filter(user=request.user).aggregate(Sum('hours'))['hours__sum'] or 0)
            unlocked_count = UnlockedAchievement.objects.filter(user=request.user).count()
        else:
            profile = None
            total = 0.0
            unlocked_count = 0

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
            'total_hours': 0.0,
            'total_goal': TOTAL_GOAL,
            'unlocked_count': 0,
            'achievement_total': 0,
        }
