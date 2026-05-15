from django.contrib import admin
from .models import Activity, ActivityDocument, UserProfile, UnlockedAchievement


class ActivityDocumentInline(admin.TabularInline):
    model = ActivityDocument
    extra = 0
    readonly_fields = ['file_type', 'file_size', 'uploaded_at']


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'year', 'hours', 'date', 'created_at']
    list_filter = ['category', 'year']
    search_fields = ['title', 'description']
    inlines = [ActivityDocumentInline]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'current_year', 'conquest_mode']


@admin.register(UnlockedAchievement)
class UnlockedAchievementAdmin(admin.ModelAdmin):
    list_display = ['achievement_id', 'unlocked_at']


@admin.register(ActivityDocument)
class ActivityDocumentAdmin(admin.ModelAdmin):
    list_display = ['name', 'activity', 'file_type', 'file_size', 'uploaded_at']
