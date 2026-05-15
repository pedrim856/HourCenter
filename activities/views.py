import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, FileResponse, Http404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Sum, Count

from .models import Activity, ActivityDocument, UserProfile, UnlockedAchievement
from .forms import ActivityForm, ProfileForm
from .data import CATEGORIES, CATEGORY_MAP, ACHIEVEMENT_DEFS, TOTAL_GOAL
from .achievements import (
    check_achievements, get_achievement_progress,
    get_total_hours, get_category_hours, get_category_year_hours,
)


def _get_profile():
    profile, _ = UserProfile.objects.get_or_create(
        pk=1, defaults={'name': '', 'current_year': 1}
    )
    return profile


def _add_achievement_messages(request, newly_unlocked):
    for ach in newly_unlocked:
        messages.success(
            request,
            json.dumps({'type': 'achievement', 'name': ach['name'], 'emoji': ach['emoji']}),
            extra_tags='achievement',
        )


# ─── Dashboard ────────────────────────────────────────────────────────────────

def dashboard(request):
    profile = _get_profile()
    total = get_total_hours()
    pct = min(100.0, (total / TOTAL_GOAL) * 100)

    year_hours = {y: float(
        Activity.objects.filter(year=y).aggregate(Sum('hours'))['hours__sum'] or 0
    ) for y in [1, 2, 3]}

    cats_with_hours = []
    for cat in CATEGORIES:
        h = float(
            Activity.objects.filter(category=cat['id']).aggregate(Sum('hours'))['hours__sum'] or 0
        )
        if h > 0:
            max_h = cat['limit_per_year'] * 3 if cat['limit_per_year'] else max(h, 40)
            cats_with_hours.append({**cat, 'hours': h, 'pct': min(100, (h / max_h) * 100)})

    recent = Activity.objects.prefetch_related('documents').order_by('-created_at')[:5]

    unlocked_ids = list(UnlockedAchievement.objects.order_by('-unlocked_at').values_list('achievement_id', flat=True)[:3])
    unlocked_recent = [a for uid in unlocked_ids for a in ACHIEVEMENT_DEFS if a['id'] == uid]

    newly_unlocked = check_achievements(profile)
    show_conquest = any(a['id'] == 'graduate' for a in newly_unlocked)
    _add_achievement_messages(request, newly_unlocked)

    return render(request, 'dashboard.html', {
        'active_page': 'dashboard',
        'total': total,
        'pct': pct,
        'year_hours': year_hours,
        'cats_with_hours': cats_with_hours,
        'recent': recent,
        'unlocked_recent': unlocked_recent,
        'show_conquest_overlay': show_conquest,
        'activity_count': Activity.objects.count(),
        'doc_count': ActivityDocument.objects.count(),
    })


# ─── Activities ───────────────────────────────────────────────────────────────

def activities_list(request):
    qs = Activity.objects.prefetch_related('documents').all()

    filter_year = request.GET.get('year', '')
    filter_cat = request.GET.get('category', '')

    if filter_year:
        qs = qs.filter(year=filter_year)
    if filter_cat:
        qs = qs.filter(category=filter_cat)

    total = get_total_hours()

    return render(request, 'activities_list.html', {
        'active_page': 'activities',
        'activities': qs,
        'categories': CATEGORIES,
        'filter_year': filter_year,
        'filter_cat': filter_cat,
        'total': total,
        'activity_count': Activity.objects.count(),
    })


def activity_add(request):
    profile = _get_profile()

    cat_year_hours = {}
    for cat in CATEGORIES:
        for y in [1, 2, 3]:
            cat_year_hours[f'{cat["id"]}-{y}'] = get_category_year_hours(cat['id'], y)

    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.year = int(form.cleaned_data['year'])
            activity.save()

            for f in request.FILES.getlist('files'):
                if f.size > 5 * 1024 * 1024:
                    messages.warning(request, f'Arquivo "{f.name}" excede 5MB e foi ignorado.')
                    continue
                doc = ActivityDocument(
                    activity=activity,
                    name=f.name,
                    file_type=f.content_type or '',
                    file_size=f.size,
                )
                doc.file.save(f.name, f)
                doc.save()

            newly_unlocked = check_achievements(profile)
            _add_achievement_messages(request, newly_unlocked)
            messages.success(request, f'✅ Atividade "{activity.title}" adicionada com +{activity.hours}h!')
            return redirect('activities')
    else:
        form = ActivityForm(initial={'year': profile.current_year})

    return render(request, 'activity_form.html', {
        'active_page': 'activities',
        'form': form,
        'categories': CATEGORIES,
        'categories_json': json.dumps(CATEGORIES),
        'cat_year_hours_json': json.dumps(cat_year_hours),
        'editing': False,
    })


def activity_edit(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    profile = _get_profile()

    cat_year_hours = {}
    for cat in CATEGORIES:
        for y in [1, 2, 3]:
            h = get_category_year_hours(cat['id'], y)
            if cat['id'] == activity.category and y == activity.year:
                h -= float(activity.hours)
            cat_year_hours[f'{cat["id"]}-{y}'] = h

    if request.method == 'POST':
        form = ActivityForm(request.POST, instance=activity)
        if form.is_valid():
            act = form.save(commit=False)
            act.year = int(form.cleaned_data['year'])
            act.save()

            for f in request.FILES.getlist('files'):
                if f.size > 5 * 1024 * 1024:
                    messages.warning(request, f'Arquivo "{f.name}" excede 5MB e foi ignorado.')
                    continue
                doc = ActivityDocument(
                    activity=act,
                    name=f.name,
                    file_type=f.content_type or '',
                    file_size=f.size,
                )
                doc.file.save(f.name, f)
                doc.save()

            newly_unlocked = check_achievements(profile)
            _add_achievement_messages(request, newly_unlocked)
            messages.success(request, f'✏️ Atividade "{act.title}" atualizada!')
            return redirect('activities')
    else:
        form = ActivityForm(instance=activity, initial={'year': activity.year})

    return render(request, 'activity_form.html', {
        'active_page': 'activities',
        'form': form,
        'activity': activity,
        'categories': CATEGORIES,
        'categories_json': json.dumps(CATEGORIES),
        'cat_year_hours_json': json.dumps(cat_year_hours),
        'editing': True,
    })


@require_POST
def activity_delete(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    title = activity.title
    activity.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    messages.success(request, f'🗑️ Atividade "{title}" excluída.')
    return redirect('activities')


@require_POST
def document_delete(request, pk):
    doc = get_object_or_404(ActivityDocument, pk=pk)
    doc.file.delete(save=False)
    doc.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    return redirect('documents')


# ─── Documents ────────────────────────────────────────────────────────────────

def documents(request):
    docs = ActivityDocument.objects.select_related('activity').order_by('-uploaded_at')
    return render(request, 'documents.html', {
        'active_page': 'documents',
        'documents': docs,
    })


def document_view(request, pk):
    doc = get_object_or_404(ActivityDocument, pk=pk)
    try:
        file_handle = doc.file.open('rb')
    except FileNotFoundError:
        raise Http404('Arquivo não encontrado')

    if doc.file_type.startswith('image/'):
        return FileResponse(file_handle, content_type=doc.file_type)
    if 'pdf' in doc.file_type:
        response = FileResponse(file_handle, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="{doc.name}"'
        return response
    return FileResponse(file_handle, as_attachment=True, filename=doc.name)


# ─── Achievements ─────────────────────────────────────────────────────────────

def achievements_view(request):
    unlocked_ids = set(
        UnlockedAchievement.objects.values_list('achievement_id', flat=True)
    )
    unlocked_dates = {
        ua.achievement_id: ua.unlocked_at
        for ua in UnlockedAchievement.objects.all()
    }

    achievements_data = []
    for ach in ACHIEVEMENT_DEFS:
        is_unlocked = ach['id'] in unlocked_ids
        progress = None if is_unlocked else get_achievement_progress(ach['id'])
        achievements_data.append({
            **ach,
            'unlocked': is_unlocked,
            'unlocked_at': unlocked_dates.get(ach['id']),
            'progress': progress,
        })

    return render(request, 'achievements.html', {
        'active_page': 'achievements',
        'achievements': achievements_data,
        'unlocked_count': len(unlocked_ids),
        'total_count': len(ACHIEVEMENT_DEFS),
    })


# ─── History ──────────────────────────────────────────────────────────────────

def history(request):
    search = request.GET.get('q', '').strip()
    qs = Activity.objects.prefetch_related('documents').order_by('-date', '-created_at')

    if search:
        from django.db.models import Q
        qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))

    # Group by month
    from itertools import groupby
    from django.utils.formats import date_format

    grouped = {}
    for act in qs:
        d = act.date or act.created_at.date()
        key = d.strftime('%B de %Y').capitalize()
        grouped.setdefault(key, []).append(act)

    return render(request, 'history.html', {
        'active_page': 'history',
        'grouped': grouped,
        'search': search,
        'total_count': qs.count(),
    })


# ─── Settings ─────────────────────────────────────────────────────────────────

def settings_view(request):
    profile = _get_profile()

    cat_year_matrix = []
    for cat in CATEGORIES:
        row = {'cat': cat, 'years': [], 'total': 0}
        for y in [1, 2, 3]:
            h = get_category_year_hours(cat['id'], y)
            row['years'].append({'year': y, 'hours': h, 'over': cat['limit_per_year'] and h > cat['limit_per_year']})
            row['total'] += h
        if row['total'] > 0:
            cat_year_matrix.append(row)

    year_totals = {y: float(
        Activity.objects.filter(year=y).aggregate(Sum('hours'))['hours__sum'] or 0
    ) for y in [1, 2, 3]}

    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Configurações salvas!')
            return redirect('settings')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'settings_page.html', {
        'active_page': 'settings',
        'form': form,
        'cat_year_matrix': cat_year_matrix,
        'year_totals': year_totals,
        'total': get_total_hours(),
    })
