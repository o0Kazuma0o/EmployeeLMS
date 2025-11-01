from django.contrib import admin
from dal import autocomplete
from . import models
from .models import Branch
from django import forms
from unfold.admin import ModelAdmin as UnfoldModelAdmin
from django.contrib.auth.hashers import make_password
from django.utils.html import format_html
from django.utils.safestring import mark_safe

@admin.register(models.Department)
class DepartmentAdmin(UnfoldModelAdmin):
    list_display = ('id', 'title', 'department_code' , 'description')
    
@admin.register(models.Branch)
class BranchAdmin(UnfoldModelAdmin):
    list_display = ('id', 'title', 'department', 'branch_code', 'description')
    
    def department(self, obj):
        return obj.department.title if obj.department else "No Department"

class BranchAutoComplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        qs = Branch.objects.all()
        department_id = self.forwarded.get('department', None)
        if department_id:
            qs = qs.filter(department_id=department_id)
        return qs

@admin.register(models.Instructor)
class InstructorAdmin(UnfoldModelAdmin):
    list_display = ('id', 'full_name', 'department', 'email', 'mobile_number')
    
    def save_model(self, request, obj, form, change):
        # Only hash if not already hashed
        if obj.password and not obj.password.startswith('pbkdf2_'):
            obj.password = make_password(obj.password)
        super().save_model(request, obj, form, change)
        
class CourseForm(forms.ModelForm):
    class Meta:
        model = models.Course
        fields = '__all__'
        widgets = {
            'branch': autocomplete.ModelSelect2(
                url='branch-autocomplete',
                forward=['department'],
            ),
        }
    class Media:
        css = {
            'all': ('admin-dark.css',)
        }
        
class ChapterForm(forms.ModelForm):
    class Meta:
        model = models.Chapter
        fields = '__all__'
        
# Register CourseRegistration in admin for Unfold sidebar
@admin.register(models.CourseRegistration)
class CourseRegistrationAdmin(UnfoldModelAdmin):
    list_display = ('id', 'course', 'employee_full_name', 'date_registered')
    list_filter = ('course', 'employee', 'date_registered')

    def employee_full_name(self, obj):
        return obj.employee.full_name
    employee_full_name.short_description = 'Employee'
    
@admin.register(models.Course)
class CourseAdmin(UnfoldModelAdmin):
    form = CourseForm
    list_display = ('id', 'title', 'department', 'branch', 'instructor', 'description', 'is_approved', 'approval_buttons')
    list_filter = ('is_approved', 'department', 'branch')
    actions = ['approve_courses', 'decline_courses']

    def approve_courses(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"{updated} course(s) approved.")
    approve_courses.short_description = "Approve selected courses"

    def decline_courses(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f"{updated} course(s) declined.")
    decline_courses.short_description = "Decline selected courses"

    def approval_buttons(self, obj):
        # Stack buttons/labels vertically, centered
        if obj.is_approved:
            return mark_safe(
                '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;">'
                '<span style="display:inline-flex;align-items:center;font-weight:600;color:#22c55e;background:#1a2e1a;padding:6px 24px;border-radius:20px;font-size:15px;gap:8px;min-width:120px;justify-content:center;">'
                '<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" fill="#22c55e" viewBox="0 0 20 20"><path d="M16.707 6.293a1 1 0 00-1.414 0L9 12.586l-2.293-2.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"/></svg>'
                'Approved</span>'
                '<a class="button" style="background:#dc3545;color:#fff;border:none;padding:6px 24px;border-radius:20px;font-weight:600;font-size:15px;transition:background 0.2s;min-width:120px;display:inline-flex;align-items:center;justify-content:center;gap:8px;" href="?decline={}">' 
                '<svg style="vertical-align:middle;margin-right:4px;" width="16" height="16" fill="#fff" viewBox="0 0 20 20"><path d="M6.293 6.293a1 1 0 011.414 0L10 8.586l2.293-2.293a1 1 0 111.414 1.414L11.414 10l2.293 2.293a1 1 0 01-1.414 1.414L10 11.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.586 10 6.293 7.707a1 1 0 010-1.414z"/></svg>'
                'Decline</a>'
                '</div>'
            .format(obj.id))
        else:
            return mark_safe(
                '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;">'
                '<a class="button" style="background:#22c55e;color:#fff;border:none;padding:6px 24px;border-radius:20px;font-weight:600;font-size:15px;transition:background 0.2s;min-width:120px;display:inline-flex;align-items:center;justify-content:center;gap:8px;" href="?approve={}">' 
                '<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" fill="#fff" viewBox="0 0 20 20"><path d="M16.707 6.293a1 1 0 00-1.414 0L9 12.586l-2.293-2.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"/></svg>'
                'Approve</a>'
                '<span style="display:inline-flex;align-items:center;font-weight:600;color:#dc3545;background:#2a1a1a;padding:6px 24px;border-radius:20px;font-size:15px;gap:8px;min-width:120px;justify-content:center;">'
                '<svg style="vertical-align:middle;margin-right:4px;" width="16" height="16" fill="#dc3545" viewBox="0 0 20 20"><path d="M6.293 6.293a1 1 0 011.414 0L10 8.586l2.293-2.293a1 1 0 111.414 1.414L11.414 10l2.293 2.293a1 1 0 01-1.414 1.414L10 11.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.586 10 6.293 7.707a1 1 0 010-1.414z"/></svg>'
                'Pending</span>'
                '</div>'
            .format(obj.id))
    approval_buttons.allow_tags = True
    approval_buttons.short_description = 'Approval'

    def changelist_view(self, request, extra_context=None):
        # Inline approve/decline via GET param
        approve_id = request.GET.get('approve')
        decline_id = request.GET.get('decline')
        if approve_id:
            models.Course.objects.filter(id=approve_id).update(is_approved=True)
        if decline_id:
            models.Course.objects.filter(id=decline_id).update(is_approved=False)
        return super().changelist_view(request, extra_context)
    
@admin.register(models.Employee)
class EmployeeAdmin(UnfoldModelAdmin):
    list_display = ('id', 'full_name', 'department', 'email', 'mobile_number')
    
    def save_model(self, request, obj, form, change):
        if obj.password and not obj.password.startswith('pbkdf2_'):
            obj.password = make_password(obj.password)
        super().save_model(request, obj, form, change)
    
@admin.register(models.Chapter)
class ChapterAdmin(UnfoldModelAdmin):
    list_display = ('id', 'course', 'title', 'short_content', 'video', 'is_approved', 'approval_buttons')
    def short_content(self, obj):
        # Remove HTML tags and limit to 5 lines and 120 chars
        import re
        text = re.sub('<[^<]+?>', '', obj.content or '')
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        preview_lines = lines[:5]
        preview = ' '.join(preview_lines)
        preview = preview[:120]
        if len(lines) > 5 or len(text) > 120:
            preview += '...'
        return mark_safe('<div style="max-width:320px;white-space:normal;overflow:hidden;">{}</div>'.format(preview))
    short_content.short_description = 'Content'
    list_filter = ('is_approved', 'course')
    actions = ['approve_chapters', 'decline_chapters']

    def approve_chapters(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"{updated} chapter(s) approved.")
    approve_chapters.short_description = "Approve selected chapters"

    def decline_chapters(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f"{updated} chapter(s) declined.")
    decline_chapters.short_description = "Decline selected chapters"

    def approval_buttons(self, obj):
        if obj.is_approved:
            return mark_safe(
                '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;">'
                '<span style="display:inline-flex;align-items:center;font-weight:600;color:#22c55e;background:#1a2e1a;padding:6px 24px;border-radius:20px;font-size:15px;gap:8px;min-width:120px;justify-content:center;">'
                '<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" fill="#22c55e" viewBox="0 0 20 20"><path d="M16.707 6.293a1 1 0 00-1.414 0L9 12.586l-2.293-2.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"/></svg>'
                'Approved</span>'
                '<a class="button" style="background:#dc3545;color:#fff;border:none;padding:6px 24px;border-radius:20px;font-weight:600;font-size:15px;transition:background 0.2s;min-width:120px;display:inline-flex;align-items:center;justify-content:center;gap:8px;" href="?decline={}">'.format(obj.id) +
                '<svg style="vertical-align:middle;margin-right:4px;" width="16" height="16" fill="#fff" viewBox="0 0 20 20"><path d="M6.293 6.293a1 1 0 011.414 0L10 8.586l2.293-2.293a1 1 0 111.414 1.414L11.414 10l2.293 2.293a1 1 0 01-1.414 1.414L10 11.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.586 10 6.293 7.707a1 1 0 010-1.414z"/></svg>'
                'Decline</a>'
                '</div>'
            )
        else:
            return mark_safe(
                '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;">'
                '<a class="button" style="background:#22c55e;color:#fff;border:none;padding:6px 24px;border-radius:20px;font-weight:600;font-size:15px;transition:background 0.2s;min-width:120px;display:inline-flex;align-items:center;justify-content:center;gap:8px;" href="?approve={}">'.format(obj.id) +
                '<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" fill="#fff" viewBox="0 0 20 20"><path d="M16.707 6.293a1 1 0 00-1.414 0L9 12.586l-2.293-2.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"/></svg>'
                'Approve</a>'
                '<span style="display:inline-flex;align-items:center;font-weight:600;color:#dc3545;background:#2a1a1a;padding:6px 24px;border-radius:20px;font-size:15px;gap:8px;min-width:120px;justify-content:center;">'
                '<svg style="vertical-align:middle;margin-right:4px;" width="16" height="16" fill="#dc3545" viewBox="0 0 20 20"><path d="M6.293 6.293a1 1 0 011.414 0L10 8.586l2.293-2.293a1 1 0 111.414 1.414L11.414 10l2.293 2.293a1 1 0 01-1.414 1.414L10 11.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.586 10 6.293 7.707a1 1 0 010-1.414z"/></svg>'
                'Pending</span>'
                '</div>'
            )
    approval_buttons.allow_tags = True
    approval_buttons.short_description = 'Approval'

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve')
        decline_id = request.GET.get('decline')
        if approve_id:
            models.Chapter.objects.filter(id=approve_id).update(is_approved=True)
        if decline_id:
            models.Chapter.objects.filter(id=decline_id).update(is_approved=False)
        return super().changelist_view(request, extra_context)
    
# Register all remaining models for Unfold admin dashboard
@admin.register(models.CourseRating)
class CourseRatingAdmin(UnfoldModelAdmin):
    list_display = ('id', 'course', 'employee_full_name', 'rating', 'date_rated')
    list_filter = ('course', 'employee', 'rating', 'date_rated')

    def employee_full_name(self, obj):
        return obj.employee.full_name
    employee_full_name.short_description = 'Employee'

@admin.register(models.Quiz)
class QuizAdmin(UnfoldModelAdmin):
    list_display = ('id', 'chapter', 'title', 'created_by', 'date_created', 'is_approved', 'approval_buttons')
    list_filter = ('chapter', 'created_by', 'date_created', 'is_approved')
    actions = ['approve_quizzes', 'decline_quizzes']

    def approve_quizzes(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"{updated} quiz/quizzes approved.")
    approve_quizzes.short_description = "Approve selected quizzes"

    def decline_quizzes(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f"{updated} quiz/quizzes declined.")
    decline_quizzes.short_description = "Decline selected quizzes"

    def approval_buttons(self, obj):
        if obj.is_approved:
            return mark_safe(
                '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;">'
                '<span style="display:inline-flex;align-items:center;font-weight:600;color:#22c55e;background:#1a2e1a;padding:6px 24px;border-radius:20px;font-size:15px;gap:8px;min-width:120px;justify-content:center;">'
                '<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" fill="#22c55e" viewBox="0 0 20 20"><path d="M16.707 6.293a1 1 0 00-1.414 0L9 12.586l-2.293-2.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"/></svg>'
                'Approved</span>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:6px 24px;border-radius:20px;font-weight:600;font-size:15px;transition:background 0.2s;min-width:120px;display:inline-flex;align-items:center;justify-content:center;gap:8px;" href="?decline={obj.id}">' 
                '<svg style="vertical-align:middle;margin-right:4px;" width="16" height="16" fill="#fff" viewBox="0 0 20 20"><path d="M6.293 6.293a1 1 0 011.414 0L10 8.586l2.293-2.293a1 1 0 111.414 1.414L11.414 10l2.293 2.293a1 1 0 01-1.414 1.414L10 11.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.586 10 6.293 7.707a1 1 0 010-1.414z"/></svg>'
                'Decline</a>'
                '</div>'
            )
        else:
            return mark_safe(
                '<div style="display:flex;flex-direction:column;align-items:center;gap:8px;">'
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:6px 24px;border-radius:20px;font-weight:600;font-size:15px;transition:background 0.2s;min-width:120px;display:inline-flex;align-items:center;justify-content:center;gap:8px;" href="?approve={obj.id}">' 
                '<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" fill="#fff" viewBox="0 0 20 20"><path d="M16.707 6.293a1 1 0 00-1.414 0L9 12.586l-2.293-2.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"/></svg>'
                'Approve</a>'
                '<span style="display:inline-flex;align-items:center;font-weight:600;color:#dc3545;background:#2a1a1a;padding:6px 24px;border-radius:20px;font-size:15px;gap:8px;min-width:120px;justify-content:center;">'
                '<svg style="vertical-align:middle;margin-right:4px;" width="16" height="16" fill="#dc3545" viewBox="0 0 20 20"><path d="M6.293 6.293a1 1 0 011.414 0L10 8.586l2.293-2.293a1 1 0 111.414 1.414L11.414 10l2.293 2.293a1 1 0 01-1.414 1.414L10 11.414l-2.293 2.293a1 1 0 01-1.414-1.414L8.586 10 6.293 7.707a1 1 0 010-1.414z"/></svg>'
                'Pending</span>'
                '</div>'
            )
    approval_buttons.allow_tags = True
    approval_buttons.short_description = 'Approval'

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve')
        decline_id = request.GET.get('decline')
        if approve_id:
            models.Quiz.objects.filter(id=approve_id).update(is_approved=True)
        if decline_id:
            models.Quiz.objects.filter(id=decline_id).update(is_approved=False)
        return super().changelist_view(request, extra_context)

@admin.register(models.QuizQuestion)
class QuizQuestionAdmin(UnfoldModelAdmin):
    list_display = ('id', 'quiz', 'question_text', 'question_type', 'points', 'correct_answer', 'case_sensitive')
    list_filter = ('quiz', 'question_type', 'case_sensitive')

@admin.register(models.QuizChoice)
class QuizChoiceAdmin(UnfoldModelAdmin):
    list_display = ('id', 'question', 'choice_text', 'is_correct')
    list_filter = ('question', 'is_correct')

@admin.register(models.EmployeeQuizAttempt)
class EmployeeQuizAttemptAdmin(UnfoldModelAdmin):
    list_display = ('id', 'quiz', 'employee_full_name', 'date_attempted', 'is_complete', 'score')
    list_filter = ('quiz', 'employee', 'is_complete', 'date_attempted')

    def employee_full_name(self, obj):
        return obj.employee.full_name
    employee_full_name.short_description = 'Employee'

@admin.register(models.EmployeeQuizAnswer)
class EmployeeQuizAnswerAdmin(UnfoldModelAdmin):
    list_display = ('id', 'attempt', 'question', 'answer_text', 'selected_choice', 'is_correct')
    list_filter = ('attempt', 'question', 'is_correct')
    

@admin.register(models.CourseEditRequest)
class CourseEditRequestAdmin(UnfoldModelAdmin):
    list_display = ('id', 'course', 'requested_by', 'status', 'date_requested', 'admin_comment', 'edit_summary', 'action_buttons')
    list_filter = ('status', 'date_requested', 'requested_by')
    actions = ['approve_edit_requests', 'decline_edit_requests']
    readonly_fields = ('edit_summary',)

    def get_fields(self, request, obj=None):
        # Show edit_summary just above admin_comment in the detail view
        fields = [
            'course', 'title', 'description', 'department', 'branch', 'thumbnail', 'requested_by', 'status',
            'edit_summary', 'admin_comment'
        ]
        return fields

    def edit_summary(self, obj):
        # Show what fields are being changed compared to the original course
        if not obj:
            return ""
        course = obj.course
        changes = []
        if obj.title != course.title:
            changes.append(f"<b>Title:</b> <span style='color:#dc3545'>{course.title}</span> → <span style='color:#22c55e'>{obj.title}</span>")
        if obj.description != course.description:
            changes.append(f"<b>Description:</b> <span style='color:#dc3545'>{course.description[:30]}...</span> → <span style='color:#22c55e'>{obj.description[:30]}...</span>")
        if obj.department_id != course.department_id:
            changes.append(f"<b>Department:</b> <span style='color:#dc3545'>{course.department}</span> → <span style='color:#22c55e'>{obj.department}</span>")
        if obj.branch_id != course.branch_id:
            changes.append(f"<b>Branch:</b> <span style='color:#dc3545'>{course.branch}</span> → <span style='color:#22c55e'>{obj.branch}</span>")
        if obj.thumbnail and obj.thumbnail != course.thumbnail:
            changes.append(f"<b>Thumbnail:</b> <span style='color:#dc3545'>{course.thumbnail.url if course.thumbnail else 'None'}</span> → <span style='color:#22c55e'>{obj.thumbnail.url}</span>")
        if not changes:
            return mark_safe('<span style="color:#888">No changes</span>')
        return mark_safe('<br>'.join(changes))
    edit_summary.short_description = 'Edit Summary'

    def action_buttons(self, obj):
        if obj.status == 'pending':
            approve_url = f'?approve_single={obj.id}'
            decline_url = f'?decline_single={obj.id}'
            return mark_safe(
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;margin-right:8px;" href="{approve_url}">Approve</a>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;" href="{decline_url}">Decline</a>'
            )
        return mark_safe('<span style="color:#888">—</span>')
    action_buttons.short_description = 'Action'
    action_buttons.allow_tags = True

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve_single')
        decline_id = request.GET.get('decline_single')
        if approve_id:
            edit = models.CourseEditRequest.objects.filter(id=approve_id, status='pending').first()
            if edit:
                course = edit.course
                course.title = edit.title
                course.description = edit.description
                course.department = edit.department
                course.branch = edit.branch
                if edit.thumbnail:
                    course.thumbnail = edit.thumbnail
                course.save()
                edit.status = 'approved'
                edit.save()
                self.message_user(request, f"Edit request for '{course.title}' approved and applied.")
                from django.shortcuts import redirect
                return redirect(request.path)
        if decline_id:
            declined = models.CourseEditRequest.objects.filter(id=decline_id, status='pending').update(status='declined')
            if declined:
                self.message_user(request, f"Edit request declined.")
                from django.shortcuts import redirect
                return redirect(request.path)
        return super().changelist_view(request, extra_context)

    def approve_edit_requests(self, request, queryset):
        approved = 0
        for edit in queryset.filter(status='pending'):
            course = edit.course
            course.title = edit.title
            course.description = edit.description
            course.department = edit.department
            course.branch = edit.branch
            if edit.thumbnail:
                course.thumbnail = edit.thumbnail
            course.save()
            edit.status = 'approved'
            edit.save()
            approved += 1
        self.message_user(request, f"{approved} edit request(s) approved and applied.")
    approve_edit_requests.short_description = "Approve and apply selected edit requests"

    def decline_edit_requests(self, request, queryset):
        declined = queryset.filter(status='pending').update(status='declined')
        self.message_user(request, f"{declined} edit request(s) declined.")
    decline_edit_requests.short_description = "Decline selected edit requests"
    
# Register CourseDeleteRequest for Unfold admin dashboard
@admin.register(models.CourseDeleteRequest)
class CourseDeleteRequestAdmin(UnfoldModelAdmin):
    list_display = ('id', 'get_course_title', 'requested_by', 'status', 'date_requested', 'admin_comment', 'action_buttons')
    list_filter = ('status', 'date_requested', 'requested_by')
    actions = ['approve_delete_requests', 'decline_delete_requests']
    readonly_fields = ()

    def get_course_title(self, obj):
        if obj.course:
            return obj.course.title
        return obj.course_title or '[deleted]'
    get_course_title.short_description = 'Course Title'

    def action_buttons(self, obj):
        if obj.status == 'pending':
            approve_url = f'?approve_delete_single={obj.id}'
            decline_url = f'?decline_delete_single={obj.id}'
            return mark_safe(
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;margin-right:8px;" href="{approve_url}">Approve</a>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;" href="{decline_url}">Decline</a>'
            )
        return mark_safe('<span style="color:#888">—</span>')
    action_buttons.short_description = 'Action'
    action_buttons.allow_tags = True

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve_delete_single')
        decline_id = request.GET.get('decline_delete_single')
        if approve_id:
            delete_req = models.CourseDeleteRequest.objects.filter(id=approve_id, status='pending').first()
            if delete_req:
                course = delete_req.course
                has_chapters = course.chapter_set.exists() if course else False
                has_quizzes = course.chapter_set.filter(quizzes__isnull=False).exists() if course else False
                if has_chapters or has_quizzes:
                    self.message_user(request, f"Cannot delete course '{course}': Please delete all related chapters and quizzes first.", level='error')
                    from django.shortcuts import redirect
                    return redirect(request.path)
                # Save course title for audit before deletion
                if course and not delete_req.course_title:
                    delete_req.course_title = course.title
                delete_req.status = 'approved'
                delete_req.save()
                if course:
                    course_obj = type(course).objects.get(pk=course.pk)
                    course_obj.delete()
                # Use the course title directly for the message
                course_title = course.title if course else (delete_req.course_title or '[deleted]')
                self.message_user(request, f"Delete request for '{course_title}' approved and course deleted.")
                from django.shortcuts import redirect
                return redirect(request.path)
        if decline_id:
            declined = models.CourseDeleteRequest.objects.filter(id=decline_id, status='pending').update(status='declined')
            if declined:
                self.message_user(request, f"Delete request declined.")
                from django.shortcuts import redirect
                return redirect(request.path)
        return super().changelist_view(request, extra_context)

    def approve_delete_requests(self, request, queryset):
        approved = 0
        for delete_req in queryset.filter(status='pending'):
            course = delete_req.course
            has_chapters = course.chapter_set.exists() if course else False
            has_quizzes = course.chapter_set.filter(quizzes__isnull=False).exists() if course else False
            if has_chapters or has_quizzes:
                self.message_user(request, f"Cannot delete course '{course}': Please delete all related chapters and quizzes first.", level='error')
                continue
            # Save course title for audit before deletion
            if course and not delete_req.course_title:
                delete_req.course_title = course.title
            delete_req.status = 'approved'
            delete_req.save()
            if course:
                course_obj = type(course).objects.get(pk=course.pk)
                course_obj.delete()
            approved += 1
        self.message_user(request, f"{approved} delete request(s) approved and courses deleted.")
    approve_delete_requests.short_description = "Approve and delete selected courses"

    def decline_delete_requests(self, request, queryset):
        declined = queryset.filter(status='pending').update(status='declined')
        self.message_user(request, f"{declined} delete request(s) declined.")
    decline_delete_requests.short_description = "Decline selected delete requests"
    
# Register ChapterEditRequest for Unfold admin dashboard
@admin.register(models.ChapterEditRequest)
class ChapterEditRequestAdmin(UnfoldModelAdmin):
    list_display = ('id', 'chapter', 'requested_by', 'status', 'date_requested', 'admin_comment', 'edit_summary', 'action_buttons')
    list_filter = ('status', 'date_requested', 'requested_by')
    actions = ['approve_edit_requests', 'decline_edit_requests']
    readonly_fields = ('edit_summary',)

    def get_fields(self, request, obj=None):
        fields = [
            'chapter', 'title', 'content', 'video', 'video_link', 'requested_by', 'status',
            'edit_summary', 'admin_comment'
        ]
        return fields

    def edit_summary(self, obj):
        if not obj:
            return ""
        chapter = obj.chapter
        changes = []
        if obj.title != chapter.title:
            changes.append(f"<b>Title:</b> <span style='color:#dc3545'>{chapter.title}</span> → <span style='color:#22c55e'>{obj.title}</span>")
        if obj.content != chapter.content:
            # Show only first 30 chars for summary
            changes.append(f"<b>Content:</b> <span style='color:#dc3545'>{chapter.content[:30]}...</span> → <span style='color:#22c55e'>{obj.content[:30]}...</span>")
        if obj.video and obj.video != chapter.video:
            changes.append(f"<b>Video:</b> <span style='color:#dc3545'>{chapter.video.url if chapter.video else 'None'}</span> → <span style='color:#22c55e'>{obj.video.url}</span>")
        if obj.video_link != chapter.video_link:
            changes.append(f"<b>Video Link:</b> <span style='color:#dc3545'>{chapter.video_link}</span> → <span style='color:#22c55e'>{obj.video_link}</span>")
        if not changes:
            return mark_safe('<span style="color:#888">No changes</span>')
        # If in list view, show only first 5 changes
        import inspect
        frame = inspect.currentframe()
        if hasattr(obj, '_show_full_summary') and obj._show_full_summary:
            return mark_safe('<br>'.join(changes))
        short_changes = changes[:5]
        if len(changes) > 5:
            short_changes.append('<span style="color:#888">...and more</span>')
        return mark_safe('<br>'.join(short_changes))
    def get_readonly_fields(self, request, obj=None):
        # In detail view, show full summary
        fields = list(super().get_readonly_fields(request, obj))
        if obj:
            obj._show_full_summary = True
        return fields
    edit_summary.short_description = 'Edit Summary'

    def action_buttons(self, obj):
        if obj.status == 'pending':
            approve_url = f'?approve_single={obj.id}'
            decline_url = f'?decline_single={obj.id}'
            return mark_safe(
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;margin-right:8px;" href="{approve_url}">Approve</a>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;" href="{decline_url}">Decline</a>'
            )
        return mark_safe('<span style="color:#888">—</span>')
    action_buttons.short_description = 'Action'
    action_buttons.allow_tags = True

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve_single')
        decline_id = request.GET.get('decline_single')
        if approve_id:
            edit = models.ChapterEditRequest.objects.filter(id=approve_id, status='pending').first()
            if edit:
                chapter = edit.chapter
                chapter.title = edit.title
                chapter.content = edit.content
                # If no new video uploaded, keep previous video
                if edit.video:
                    chapter.video = edit.video
                # If no video in edit request, keep previous video
                elif chapter.video:
                    chapter.video = chapter.video
                else:
                    chapter.video = None
                chapter.video_link = edit.video_link
                chapter.save()
                edit.status = 'approved'
                edit.save()
                self.message_user(request, f"Edit request for '{chapter.title}' approved and applied.")
                from django.shortcuts import redirect
                return redirect(request.path)
        if decline_id:
            declined = models.ChapterEditRequest.objects.filter(id=decline_id, status='pending').update(status='declined')
            if declined:
                self.message_user(request, f"Edit request declined.")
                from django.shortcuts import redirect
                return redirect(request.path)
        return super().changelist_view(request, extra_context)

    def approve_edit_requests(self, request, queryset):
        approved = 0
        for edit in queryset.filter(status='pending'):
            chapter = edit.chapter
            chapter.title = edit.title
            chapter.content = edit.content
            chapter.video = edit.video
            chapter.video_link = edit.video_link
            chapter.save()
            edit.status = 'approved'
            edit.save()
            approved += 1
        self.message_user(request, f"{approved} edit request(s) approved and applied.")
    approve_edit_requests.short_description = "Approve and apply selected edit requests"

    def decline_edit_requests(self, request, queryset):
        declined = queryset.filter(status='pending').update(status='declined')
        self.message_user(request, f"{declined} edit request(s) declined.")
    decline_edit_requests.short_description = "Decline selected edit requests"

# Register ChapterDeleteRequest for Unfold admin dashboard
@admin.register(models.ChapterDeleteRequest)
class ChapterDeleteRequestAdmin(UnfoldModelAdmin):
    list_display = ('id', 'get_chapter_title', 'requested_by', 'status', 'date_requested', 'admin_comment', 'action_buttons')
    list_filter = ('status', 'date_requested', 'requested_by')
    actions = ['approve_delete_requests', 'decline_delete_requests']
    readonly_fields = ()

    def get_chapter_title(self, obj):
        if obj.chapter:
            return obj.chapter.title
        return obj.chapter_title or '[deleted]'
    get_chapter_title.short_description = 'Chapter Title'

    def action_buttons(self, obj):
        if obj.status == 'pending':
            approve_url = f'?approve_delete_single={obj.id}'
            decline_url = f'?decline_delete_single={obj.id}'
            return mark_safe(
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;margin-right:8px;" href="{approve_url}">Approve</a>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;" href="{decline_url}">Decline</a>'
            )
        return mark_safe('<span style="color:#888">—</span>')
    action_buttons.short_description = 'Action'
    action_buttons.allow_tags = True

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve_delete_single')
        decline_id = request.GET.get('decline_delete_single')
        if approve_id:
            delete_req = models.ChapterDeleteRequest.objects.filter(id=approve_id, status='pending').first()
            if delete_req:
                chapter = delete_req.chapter
                # Save chapter title for audit before deletion
                if chapter and not delete_req.chapter_title:
                    delete_req.chapter_title = chapter.title
                delete_req.status = 'approved'
                delete_req.save()
                if chapter:
                    chapter_obj = type(chapter).objects.get(pk=chapter.pk)
                    chapter_obj.delete()
                chapter_title = chapter.title if chapter else (delete_req.chapter_title or '[deleted]')
                self.message_user(request, f"Delete request for '{chapter_title}' approved and chapter deleted.")
                from django.shortcuts import redirect
                return redirect(request.path)
        if decline_id:
            declined = models.ChapterDeleteRequest.objects.filter(id=decline_id, status='pending').update(status='declined')
            if declined:
                self.message_user(request, f"Delete request declined.")
                from django.shortcuts import redirect
                return redirect(request.path)
        return super().changelist_view(request, extra_context)

    def approve_delete_requests(self, request, queryset):
        approved = 0
        for delete_req in queryset.filter(status='pending'):
            chapter = delete_req.chapter
            if chapter and not delete_req.chapter_title:
                delete_req.chapter_title = chapter.title
            delete_req.status = 'approved'
            delete_req.save()
            if chapter:
                chapter_obj = type(chapter).objects.get(pk=chapter.pk)
                chapter_obj.delete()
            approved += 1
        self.message_user(request, f"{approved} delete request(s) approved and chapters deleted.")
    approve_delete_requests.short_description = "Approve and delete selected chapters"

    def decline_delete_requests(self, request, queryset):
        declined = queryset.filter(status='pending').update(status='declined')
        self.message_user(request, f"{declined} delete request(s) declined.")
    decline_delete_requests.short_description = "Decline selected delete requests"
    
# Register QuizEditRequest for Unfold admin dashboard
@admin.register(models.QuizEditRequest)
class QuizEditRequestAdmin(UnfoldModelAdmin):
    list_display = ('id', 'quiz', 'requested_by', 'status', 'date_requested', 'admin_comment', 'edit_summary', 'action_buttons')
    list_filter = ('status', 'date_requested', 'requested_by')
    actions = ['approve_edit_requests', 'decline_edit_requests']
    readonly_fields = ('edit_summary', 'proposed_questions')

    def get_fields(self, request, obj=None):
        # Show only the user-friendly proposed_questions, not the raw questions_data
        fields = list(super().get_fields(request, obj))
        # Remove 'questions_data' if present
        if 'questions_data' in fields:
            fields.remove('questions_data')
        # Insert 'proposed_questions' after description if present
        if 'proposed_questions' not in fields:
            if 'description' in fields:
                idx = fields.index('description') + 1
                fields.insert(idx, 'proposed_questions')
            else:
                fields.append('proposed_questions')
        return fields

    def proposed_questions(self, obj):
        # Render all proposed questions and answers from the edit request in a user-friendly way
        import json
        from django.utils.html import escape
        try:
            questions = obj.questions_data if isinstance(obj.questions_data, list) else json.loads(getattr(obj, 'questions_data', '[]'))
        except Exception:
            questions = []
        if not questions:
            return mark_safe('<span style="color:#888">No questions in edit request</span>')
        html = ['<ol style="margin-left:1.5em">']
        for idx, q in enumerate(questions, 1):
            qtext = q.get('question_text', '')
            # Remove HTML tags for display, or show as is if you want formatting
            import re
            qtext_plain = re.sub('<[^<]+?>', '', qtext)
            qtype = q.get('question_type', '').replace('_', ' ').title()
            points = q.get('points', 1)
            correct = q.get('correct_answer', '')
            html.append(f"<li style='margin-bottom:1em'><b>Q{idx}:</b> {escape(qtext_plain)}<br>")
            html.append(f"<span style='color:#888'>Type:</span> <b>{qtype}</b> &nbsp; <span style='color:#888'>Points:</span> <b>{points}</b><br>")
            html.append(f"<span style='color:#888'>Correct Answer:</span> <span style='color:#22c55e'><b>{escape(str(correct))}</b></span>")
            # Show choices if present
            choices = q.get('choices', [])
            if choices:
                html.append('<ul style="margin:0.5em 0 0.5em 1.5em;list-style-type:circle">')
                for c in choices:
                    ctext = c.get('choice_text', '')
                    is_correct = c.get('is_correct', False)
                    style = 'color:#22c55e;font-weight:bold' if is_correct else ''
                    html.append(f"<li style='{style}'>{escape(str(ctext))}")
                    if is_correct:
                        html.append('<span style="color:#22c55e"> (Correct)</span>')
                    html.append('</li>')
                html.append('</ul>')
            html.append('</li>')
        html.append('</ol>')
        return mark_safe(''.join(html))
    proposed_questions.short_description = 'Proposed Questions & Answers'

    def edit_summary(self, obj):
        # Show what fields are being changed compared to the original quiz, including questions/answers
        if not obj:
            return ""
        quiz = obj.quiz
        changes = []
        # Title/description changes
        if obj.title != quiz.title:
            changes.append(f"<b>Title:</b> <span style='color:#dc3545'>{quiz.title}</span> → <span style='color:#22c55e'>{obj.title}</span>")
        if obj.description != quiz.description:
            changes.append(f"<b>Description:</b> <span style='color:#dc3545'>{(quiz.description or '')[:30]}...</span> → <span style='color:#22c55e'>{(obj.description or '')[:30]}...</span>")

        # Questions/answers changes
        # Try to get the proposed questions from the edit request (if stored as JSON/text field or related model)
        # For this example, assume obj has a 'questions_data' JSON/text field with the new questions, or fallback to current questions
        import json
        try:
            new_questions = json.loads(getattr(obj, 'questions_data', '[]'))
        except Exception:
            new_questions = []
        # Get current questions from the quiz
        old_questions = list(quiz.questions.all())
        # Build a map for easier comparison
        old_map = {q.question_text.strip(): q for q in old_questions}
        new_map = {q.get('question_text', '').strip(): q for q in new_questions}

        # Find added, removed, and changed questions
        added = [q for text, q in new_map.items() if text and text not in old_map]
        removed = [q for text, q in old_map.items() if text and text not in new_map]
        changed = []
        for text in set(old_map.keys()) & set(new_map.keys()):
            old_q = old_map[text]
            new_q = new_map[text]
            # Compare type, points, correct_answer, choices
            diffs = []
            if hasattr(old_q, 'question_type') and old_q.question_type != new_q.get('question_type'):
                diffs.append(f"Type: <span style='color:#dc3545'>{old_q.question_type}</span> → <span style='color:#22c55e'>{new_q.get('question_type')}</span>")
            if hasattr(old_q, 'points') and old_q.points != new_q.get('points'):
                diffs.append(f"Points: <span style='color:#dc3545'>{old_q.points}</span> → <span style='color:#22c55e'>{new_q.get('points')}</span>")
            if hasattr(old_q, 'correct_answer') and old_q.correct_answer != new_q.get('correct_answer'):
                diffs.append(f"Correct: <span style='color:#dc3545'>{old_q.correct_answer}</span> → <span style='color:#22c55e'>{new_q.get('correct_answer')}</span>")
            # Compare choices if present
            old_choices = set(c.choice_text for c in getattr(old_q, 'choices', [])) if hasattr(old_q, 'choices') else set()
            new_choices = set(c.get('choice_text') for c in new_q.get('choices', []))
            if old_choices != new_choices:
                diffs.append(f"Choices: <span style='color:#dc3545'>{', '.join(old_choices)}</span> → <span style='color:#22c55e'>{', '.join(new_choices)}</span>")
            if diffs:
                changed.append((text, diffs))

        if added:
            changes.append(f"<b>Added Questions:</b> <ul>" + ''.join(f"<li style='color:#22c55e'>{q.get('question_text')}</li>" for q in added) + "</ul>")
        if removed:
            changes.append(f"<b>Removed Questions:</b> <ul>" + ''.join(f"<li style='color:#dc3545'>{q.question_text}</li>" for q in removed) + "</ul>")
        for text, diffs in changed:
            changes.append(f"<b>Changed Question:</b> <span style='color:#888'>{text}</span><ul>" + ''.join(f"<li>{d}</li>" for d in diffs) + "</ul>")

        if not changes:
            return mark_safe('<span style="color:#888">No changes</span>')
        return mark_safe('<br>'.join(changes))
    edit_summary.short_description = 'Edit Summary'

    def action_buttons(self, obj):
        if obj.status == 'pending':
            approve_url = f'?approve_single={obj.id}'
            decline_url = f'?decline_single={obj.id}'
            return mark_safe(
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;margin-right:8px;" href="{approve_url}">Approve</a>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;" href="{decline_url}">Decline</a>'
            )
        return mark_safe('<span style="color:#888">—</span>')
    action_buttons.short_description = 'Action'
    action_buttons.allow_tags = True

    def changelist_view(self, request, extra_context=None):
        approve_id = request.GET.get('approve_single')
        decline_id = request.GET.get('decline_single')
        if approve_id:
            edit = models.QuizEditRequest.objects.filter(id=approve_id, status='pending').first()
            if edit:
                quiz = edit.quiz
                quiz.title = edit.title
                quiz.description = edit.description
                quiz.save()
                edit.status = 'approved'
                edit.save()
                self.message_user(request, f"Edit request for '{quiz.title}' approved and applied.")
                from django.shortcuts import redirect
                return redirect(request.path)
        if decline_id:
            declined = models.QuizEditRequest.objects.filter(id=decline_id, status='pending').update(status='declined')
            if declined:
                self.message_user(request, f"Edit request declined.")
                from django.shortcuts import redirect
                return redirect(request.path)
        return super().changelist_view(request, extra_context)

    def approve_edit_requests(self, request, queryset):
        approved = 0
        for edit in queryset.filter(status='pending'):
            quiz = edit.quiz
            quiz.title = edit.title
            quiz.description = edit.description
            quiz.save()
            edit.status = 'approved'
            edit.save()
            approved += 1
        self.message_user(request, f"{approved} edit request(s) approved and applied.")
    approve_edit_requests.short_description = "Approve and apply selected edit requests"

    def decline_edit_requests(self, request, queryset):
        declined = queryset.filter(status='pending').update(status='declined')
        self.message_user(request, f"{declined} edit request(s) declined.")
    decline_edit_requests.short_description = "Decline selected edit requests"
    
@admin.register(models.QuizDeleteRequest)
class QuizDeleteRequestAdmin(UnfoldModelAdmin):
    list_display = ('id', 'get_quiz_title', 'requested_by', 'status', 'date_requested', 'admin_comment', 'action_buttons')
    list_filter = ('status', 'date_requested', 'requested_by')
    actions = ['approve_delete_requests', 'decline_delete_requests']
    readonly_fields = ()

    def get_quiz_title(self, obj):
        return obj.quiz_title or (obj.quiz.title if obj.quiz else "")
    get_quiz_title.short_description = 'Quiz Title'

    def action_buttons(self, obj):
        if obj.status == 'pending':
            approve_url = f'?approve_delete_single={obj.id}'
            decline_url = f'?decline_delete_single={obj.id}'
            return mark_safe(
                f'<a class="button" style="background:#22c55e;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;margin-right:8px;" href="{approve_url}">Approve</a>'
                f'<a class="button" style="background:#dc3545;color:#fff;border:none;padding:4px 16px;border-radius:16px;font-weight:600;font-size:13px;" href="{decline_url}">Decline</a>'
            )
        return mark_safe('<span style="color:#888">—</span>')
    action_buttons.short_description = 'Action'
    action_buttons.allow_tags = True

    def changelist_view(self, request, extra_context=None):
        from django.shortcuts import redirect
        approve_id = request.GET.get('approve_delete_single')
        decline_id = request.GET.get('decline_delete_single')
        if approve_id:
            obj = self.model.objects.filter(id=approve_id, status='pending').first()
            if obj:
                quiz = obj.quiz
                # Save quiz title for audit before deletion
                if quiz and not obj.quiz_title:
                    obj.quiz_title = quiz.title
                obj.status = 'approved'
                # Set quiz to None before saving to avoid ValueError
                obj.quiz = None
                obj.save()
                if quiz:
                    from .models import EmployeeQuizAttempt, EmployeeQuizAnswer
                    EmployeeQuizAttempt.objects.filter(quiz=quiz).update(quiz=None)
                    EmployeeQuizAnswer.objects.filter(attempt__quiz=None).update(attempt=None)
                    quiz.delete()
                quiz_title = quiz.title if quiz else (obj.quiz_title or '[deleted]')
                self.message_user(request, f"Delete request for '{quiz_title}' approved and quiz deleted.")
            return redirect(request.path)
        if decline_id:
            obj = self.model.objects.filter(id=decline_id, status='pending').first()
            if obj:
                obj.status = 'declined'
                obj.save()
            return redirect(request.path)
        return super().changelist_view(request, extra_context)

    def approve_delete_requests(self, request, queryset):
        from .models import EmployeeQuizAttempt, EmployeeQuizAnswer
        for obj in queryset.filter(status='pending'):
            quiz = obj.quiz
            if quiz:
                EmployeeQuizAttempt.objects.filter(quiz=quiz).update(quiz=None)
                EmployeeQuizAnswer.objects.filter(attempt__quiz=None).update(attempt=None)
                quiz.delete()
            obj.status = 'approved'
            obj.save()
    approve_delete_requests.short_description = "Approve and delete selected quizzes"

    def decline_delete_requests(self, request, queryset):
        queryset.filter(status='pending').update(status='declined')
    decline_delete_requests.short_description = "Decline selected delete requests"
