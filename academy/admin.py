from django.contrib import admin
from django_summernote.admin import SummernoteModelAdmin
from .models import Course, Lesson, UserProgress

class CourseAdmin(SummernoteModelAdmin):
    summernote_fields = ('description',)

class LessonAdmin(SummernoteModelAdmin):
    summernote_fields = ('content',)

admin.site.register(Course, CourseAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(UserProgress)
