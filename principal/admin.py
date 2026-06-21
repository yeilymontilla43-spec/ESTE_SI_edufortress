from django.contrib import admin
from .models import Profile, Course, Session, ContentItem, FinalExamQuestion, UserSessionProgress, UserCourseProgress, Reward

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'age', 'xp', 'coins', 'chapters_read_count')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon')
    search_fields = ('title',)

class ContentItemInline(admin.TabularInline):
    model = ContentItem
    extra = 1

@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title',)
    inlines = [ContentItemInline]

@admin.register(ContentItem)
class ContentItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'session', 'item_type', 'order')
    list_filter = ('session__course', 'session', 'item_type')
    search_fields = ('title',)

@admin.register(FinalExamQuestion)
class FinalExamQuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'course', 'question_type')
    list_filter = ('course', 'question_type')
    search_fields = ('question_text',)

@admin.register(UserSessionProgress)
class UserSessionProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'session', 'completed', 'completed_at')
    list_filter = ('completed',)

@admin.register(UserCourseProgress)
class UserCourseProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'completed', 'exam_passed', 'score', 'completed_at')
    list_filter = ('completed', 'exam_passed')

@admin.register(Reward)
class RewardAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'reward_type', 'date_earned')
    list_filter = ('reward_type',)
    search_fields = ('user__username', 'title')
