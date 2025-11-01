from rest_framework import serializers
from . import models

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Department
        fields = '__all__'

class InstructorSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source='department.department_code', read_only=True)
    class Meta:
        model = models.Instructor
        fields = '__all__'

class EmployeeSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source='department.department_code', read_only=True)
    class Meta:
        model = models.Employee
        fields = '__all__'
        
class BranchSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source='department.department_code', read_only=True)
    class Meta:
        model = models.Branch
        fields = '__all__'
        
class CourseSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source='department.department_code', read_only=True)
    instructor_name = serializers.CharField(source='instructor.full_name', read_only=True)
    professional_title = serializers.CharField(source='instructor.professional_title', read_only=True)
    branch_title = serializers.CharField(source='branch.title', read_only=True)
    branch_code = serializers.CharField(source='branch.branch_code', read_only=True)
    is_approved = serializers.BooleanField(read_only=False)
    class Meta:
        model = models.Course
        fields = '__all__'
        
class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Chapter
        fields = '__all__'
        
class EmployeeCourseRegisteredSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=models.Course.objects.all(), write_only=True)
    course_detail = CourseSerializer(source='course', read_only=True)
    employee = serializers.PrimaryKeyRelatedField(queryset=models.Employee.objects.all(), write_only=True)
    employee_detail = EmployeeSerializer(source='employee', read_only=True)
    instructor_name = serializers.CharField(source='course.instructor.full_name', read_only=True)
    branch_title = serializers.CharField(source='course.branch.title', read_only=True)
    branch_code = serializers.CharField(source='course.branch.branch_code', read_only=True)

    class Meta:
        model = models.CourseRegistration
        fields = '__all__'
        
class InstructorDashboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Instructor
        fields = ['total_instructor_course', 'total_instructor_registered_employee']

class CourseRatingSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    class Meta:
        model = models.CourseRating
        fields = '__all__'
        
class QuizSerializer(serializers.ModelSerializer):
    chapter_title = serializers.CharField(source='chapter.title', read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    class Meta:
        model = models.Quiz
        fields = '__all__'

class QuizQuestionSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    correct_answer = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    case_sensitive = serializers.BooleanField(default=False)
    class Meta:
        model = models.QuizQuestion
        fields = '__all__'

class QuizChoiceSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.question_text', read_only=True)
    class Meta:
        model = models.QuizChoice
        fields = '__all__'

class EmployeeQuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    class Meta:
        model = models.EmployeeQuizAttempt
        fields = '__all__'

class EmployeeQuizAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.question_text', read_only=True)
    attempt_id = serializers.IntegerField(source='attempt.id', read_only=True)
    class Meta:
        model = models.EmployeeQuizAnswer
        fields = '__all__'

class QuizChoiceNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.QuizChoice
        fields = ['choice_text', 'is_correct']

class QuizQuestionNestedSerializer(serializers.ModelSerializer):
    choices = QuizChoiceNestedSerializer(many=True)
    case_sensitive = serializers.BooleanField(default=False)
    class Meta:
        model = models.QuizQuestion
        fields = ['question_text', 'question_type', 'points', 'correct_answer', 'choices', 'case_sensitive']

class QuizFullSerializer(serializers.ModelSerializer):
    questions = QuizQuestionNestedSerializer(many=True)
    class Meta:
        model = models.Quiz
        fields = ['chapter', 'title', 'description', 'created_by', 'questions']

    def create(self, validated_data):
        questions_data = validated_data.pop('questions')
        quiz = models.Quiz.objects.create(**validated_data)
        for q_data in questions_data:
            choices_data = q_data.pop('choices', [])
            question = models.QuizQuestion.objects.create(quiz=quiz, **q_data)
            for c_data in choices_data:
                models.QuizChoice.objects.create(question=question, **c_data)
        return quiz
    
# Serializer for CourseEditRequest
class CourseEditRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.CourseEditRequest
        fields = '__all__'

# Serializer for CourseDeleteRequest
class CourseDeleteRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.CourseDeleteRequest
        fields = '__all__'
        
# Serializer for ChapterEditRequest
class ChapterEditRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.ChapterEditRequest
        fields = '__all__'

# Serializer for ChapterDeleteRequest
class ChapterDeleteRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.ChapterDeleteRequest
        fields = '__all__'
        
# Serializer for QuizEditRequest
class QuizEditRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.QuizEditRequest
        fields = '__all__'

# Serializer for QuizDeleteRequest
class QuizDeleteRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.QuizDeleteRequest
        fields = '__all__'