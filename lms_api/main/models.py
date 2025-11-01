from django.db import models

# Department Model
class Department(models.Model):
    title = models.CharField(max_length=100)
    department_code = models.CharField(max_length=10, unique=True)
    description = models.TextField()
    
    class Meta:
        verbose_name_plural = "1. Departments"
        
    def __str__(self):
        return self.title
    
# Branch Model
class Branch(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='branches')
    title = models.CharField(max_length=100)
    branch_code = models.CharField(max_length=20)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "2. Branches"

    def __str__(self):
        return f"{self.title} ({self.department.department_code})"

# Instructor Model
class Instructor(models.Model):
    full_name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, default=1)
    professional_title = models.CharField(max_length=100, blank=True, null=True)
    email = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    mobile_number = models.CharField(max_length=15)
    address = models.TextField()
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='instructor_images/', blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "3. Instructors"
        
    def __str__(self):
        return self.full_name

    def total_instructor_course(self):
        total_courses = Course.objects.filter(instructor=self).count()
        return total_courses
    
    def total_instructor_registered_employee(self):
        total_registered = CourseRegistration.objects.filter(course__instructor=self).count()
        return total_registered
    
# Course Model
class Course(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, default=1)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses')
    instructor = models.ForeignKey('Instructor', on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    date_created = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False, help_text="Admin must approve course before it is visible/active.")

    class Meta:
        verbose_name_plural = "4. Courses"
        
    def __str__(self):
        return f"{self.title} ({'Approved' if self.is_approved else 'Pending'})"

# Employee Model
class Employee(models.Model):
    full_name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, default=1)
    email = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    mobile_number = models.CharField(max_length=15)
    address = models.TextField()
    image = models.ImageField(upload_to='employee_images/', blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "5. Employees"
        
class Chapter(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    content = models.TextField()
    video = models.FileField(upload_to='chapter_videos/', blank=True, null=True)
    video_link = models.URLField(blank=True, null=True)
    is_approved = models.BooleanField(default=False, help_text="Admin must approve chapter before it is visible/active.")

    class Meta:
        verbose_name_plural = "6. Chapters"

    def __str__(self):
        return f"{self.title} ({'Approved' if self.is_approved else 'Pending'})"
    
class CourseRegistration(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='registered_course')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='registered_employee')
    date_registered = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "7. Course Registrations"
        unique_together = ('course', 'employee')
        
    def __str__(self):
        return f"{self.employee.full_name} - {self.course.title}"

class CourseRating(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='ratings')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='course_ratings')
    rating = models.PositiveSmallIntegerField(default=0)
    date_rated = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "8. Course Ratings"
        unique_together = ('course', 'employee')

    def __str__(self):
        return f"{self.employee.full_name} rated {self.course.title}: {self.rating}"

class Quiz(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='quizzes')
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    is_approved = models.BooleanField(default=False, help_text="Admin must approve quiz before it is visible/active.")
    created_by = models.ForeignKey(Instructor, on_delete=models.CASCADE)
    date_created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "9. Quizzes"

    def __str__(self):
        return f"{self.title} ({self.chapter.title})"

class QuizQuestion(models.Model):
    QUESTION_TYPES = (
        ('multiple_choice', 'Multiple Choice'),
        ('fill_in_blank', 'Fill in the Blank'),
        ('identification', 'Identification'),
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    points = models.PositiveSmallIntegerField(default=1)
    correct_answer = models.CharField(max_length=255, blank=True, null=True, help_text="For fill in the blank and identification questions")
    case_sensitive = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "10. Quiz Questions"

    def __str__(self):
        return f"{self.question_text} ({self.get_question_type_display()})"

class QuizChoice(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='choices')
    choice_text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "11. Quiz Choices"

    def __str__(self):
        return self.choice_text

class EmployeeQuizAttempt(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='quiz_attempts')
    date_attempted = models.DateTimeField(auto_now_add=True)
    is_complete = models.BooleanField(default=False)
    score = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name_plural = "12. Employee Quiz Attempts"
        unique_together = ('quiz', 'employee')

    def __str__(self):
        return f"{self.employee.full_name} - {self.quiz.title} ({'Complete' if self.is_complete else 'Incomplete'})"

class EmployeeQuizAnswer(models.Model):
    attempt = models.ForeignKey(EmployeeQuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE)
    answer_text = models.TextField(blank=True, null=True)
    selected_choice = models.ForeignKey(QuizChoice, on_delete=models.SET_NULL, null=True, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "13. Employee Quiz Answers"

    def __str__(self):
        return f"Answer by {self.attempt.employee.full_name} to {self.question.question_text}"
    
# Model to store pending course edits for approval
class CourseEditRequest(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='edit_requests')
    title = models.CharField(max_length=150)
    description = models.TextField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE, default=1)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True)
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    requested_by = models.ForeignKey(Instructor, on_delete=models.CASCADE)
    date_requested = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "14. Course Edit Requests"

    def __str__(self):
        return f"EditRequest for {self.course.title} by {self.requested_by.full_name} ({self.status})"
    
# Model to store pending course deletions for approval
class CourseDeleteRequest(models.Model):
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name='delete_requests')
    course_title = models.CharField(max_length=150, blank=True, null=True, help_text="Course title at time of delete request (for audit)")
    requested_by = models.ForeignKey(Instructor, on_delete=models.CASCADE)
    date_requested = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "15. Course Delete Requests"

    def __str__(self):
        title = self.course.title if self.course else (self.course_title or "[deleted]")
        return f"DeleteRequest for {title} by {self.requested_by.full_name} ({self.status})"
    
# Model to store pending chapter edits for approval
class ChapterEditRequest(models.Model):
    chapter = models.ForeignKey('Chapter', on_delete=models.CASCADE, related_name='edit_requests')
    title = models.CharField(max_length=150)
    content = models.TextField()
    video = models.FileField(upload_to='chapter_videos/', blank=True, null=True)
    video_link = models.URLField(blank=True, null=True)
    requested_by = models.ForeignKey('Instructor', on_delete=models.CASCADE)
    date_requested = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "16. Chapter Edit Requests"

    def __str__(self):
        return f"EditRequest for {self.chapter.title} by {self.requested_by.full_name} ({self.status})"

# Model to store pending chapter deletions for approval
class ChapterDeleteRequest(models.Model):
    chapter = models.ForeignKey('Chapter', on_delete=models.SET_NULL, null=True, blank=True, related_name='delete_requests')
    chapter_title = models.CharField(max_length=150, blank=True, null=True, help_text="Chapter title at time of delete request (for audit)")
    requested_by = models.ForeignKey('Instructor', on_delete=models.CASCADE)
    date_requested = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "17. Chapter Delete Requests"

    def __str__(self):
        title = self.chapter.title if self.chapter else (self.chapter_title or "[deleted]")
        return f"DeleteRequest for {title} by {self.requested_by.full_name} ({self.status})"
    
# Model to store pending quiz edits for approval
from django.db.models import JSONField
class QuizEditRequest(models.Model):
    quiz = models.ForeignKey('Quiz', on_delete=models.CASCADE, related_name='edit_requests')
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    questions_data = JSONField(default=list, blank=True, null=True, help_text="Proposed questions/answers as JSON")
    requested_by = models.ForeignKey('Instructor', on_delete=models.CASCADE)
    date_requested = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = '18. Quiz Edit Requests'

    def __str__(self):
        return f"Edit Request for Quiz: {self.quiz.title} (by {self.requested_by})"
    
# Model to store pending quiz deletions for approval
class QuizDeleteRequest(models.Model):
    quiz = models.ForeignKey('Quiz', on_delete=models.SET_NULL, null=True, blank=True, related_name='delete_requests')
    quiz_title = models.CharField(max_length=150, blank=True, null=True, help_text="Quiz title at time of delete request (for audit)")
    requested_by = models.ForeignKey('Instructor', on_delete=models.CASCADE)
    date_requested = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = '19. Quiz Delete Requests'

    def __str__(self):
        return f"Delete Request for Quiz: {self.quiz_title or (self.quiz.title if self.quiz else '[deleted]')} (by {self.requested_by})"