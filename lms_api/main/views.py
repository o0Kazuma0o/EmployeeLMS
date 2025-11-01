from django.shortcuts import render
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from django.conf import settings
from rest_framework import generics, serializers
from rest_framework import permissions
from rest_framework.decorators import api_view
from .serializers import InstructorSerializer, DepartmentSerializer, CourseSerializer, ChapterSerializer, BranchSerializer, EmployeeSerializer, EmployeeCourseRegisteredSerializer, InstructorDashboardSerializer, CourseRatingSerializer, QuizSerializer, QuizQuestionSerializer, QuizChoiceSerializer, EmployeeQuizAttemptSerializer, EmployeeQuizAnswerSerializer, QuizFullSerializer, CourseDeleteRequestSerializer, CourseEditRequestSerializer, ChapterEditRequestSerializer, ChapterDeleteRequestSerializer, QuizEditRequestSerializer, QuizDeleteRequestSerializer
from . import models
from .models import Instructor, CourseDeleteRequest, CourseEditRequest, EmployeeQuizAnswer, ChapterEditRequest, ChapterDeleteRequest, QuizQuestion, QuizEditRequest, QuizDeleteRequest
import os

class InstructorList(generics.ListCreateAPIView):
    queryset = models.Instructor.objects.all()
    serializer_class = InstructorSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
    def perform_create(self, serializer):
        password = self.request.data.get('password')
        if password:
            serializer.save(password=make_password(password))
        else:
            serializer.save()
    
class InstructorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Instructor.objects.all()
    serializer_class = InstructorSerializer
   # permission_classes = [permissions.IsAuthenticated]

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        current_password = request.data.get('current_password')
        new_password = request.data.get('password')
        # If password change is requested, validate current password
        if new_password is not None:
            if not current_password:
                return Response({'detail': 'Current password is required.'}, status=status.HTTP_400_BAD_REQUEST)
            if not check_password(current_password, instance.password):
                return Response({'detail': 'Current password is incorrect.'}, status=status.HTTP_400_BAD_REQUEST)
            # Always hash the new password before saving
            if isinstance(request.data, dict):
                request.data['password'] = make_password(new_password)
            else:
                # For QueryDict (e.g., multipart/form-data)
                mutable = getattr(request.data, '_mutable', None)
                if mutable is not None:
                    request.data._mutable = True
                request.data['password'] = make_password(new_password)
                if mutable is not None:
                    request.data._mutable = mutable
        return super().update(request, *args, **kwargs)
    
class InstructorDashboard(generics.RetrieveAPIView):
    queryset = models.Instructor.objects.all()
    serializer_class = InstructorDashboardSerializer

class EmployeeList(generics.ListCreateAPIView):
    queryset = models.Employee.objects.all()
    serializer_class = EmployeeSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
    def perform_create(self, serializer):
        password = self.request.data.get('password')
        if password:
            serializer.save(password=make_password(password))
        else:
            serializer.save()
   
class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Employee.objects.all()
    serializer_class = EmployeeSerializer
   # permission_classes = [permissions.IsAuthenticated]

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        current_password = request.data.get('current_password')
        new_password = request.data.get('password')
        # If password change is requested, validate current password
        if new_password is not None:
            if not current_password:
                return Response({'detail': 'Current password is required.'}, status=status.HTTP_400_BAD_REQUEST)
            if not check_password(current_password, instance.password):
                return Response({'detail': 'Current password is incorrect.'}, status=status.HTTP_400_BAD_REQUEST)
            # Always hash the new password before saving
            if isinstance(request.data, dict):
                request.data['password'] = make_password(new_password)
            else:
                # For QueryDict (e.g., multipart/form-data)
                mutable = getattr(request.data, '_mutable', None)
                if mutable is not None:
                    request.data._mutable = True
                request.data['password'] = make_password(new_password)
                if mutable is not None:
                    request.data._mutable = mutable
        return super().update(request, *args, **kwargs)

class DepartmentList(generics.ListCreateAPIView):
    queryset = models.Department.objects.all()
    serializer_class = DepartmentSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
class DepartmentDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Department.objects.all()
    serializer_class = DepartmentSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
class BranchList(generics.ListCreateAPIView):
    queryset = models.Branch.objects.all()
    serializer_class = BranchSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
    def get_queryset(self):
        queryset = super().get_queryset()
        branch_code = self.request.query_params.get('branch_code')
        department_code = self.request.query_params.get('department_code')
        if branch_code:
            queryset = queryset.filter(branch_code=branch_code)
        if department_code:
            queryset = queryset.filter(department__department_code=department_code)
        return queryset
   
class BranchDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Branch.objects.all()
    serializer_class = BranchSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
class CourseList(generics.ListCreateAPIView):
    serializer_class = CourseSerializer
    # permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Only show approved courses by default
        return models.Course.objects.filter(is_approved=True)

    def perform_create(self, serializer):
        # New courses are not approved by default
        serializer.save(is_approved=False)
class CourseDetail(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CourseSerializer
    # permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Only show approved courses by default
        return models.Course.objects.filter(is_approved=True)
class ChapterList(generics.ListCreateAPIView):
    queryset = models.Chapter.objects.all()
    serializer_class = ChapterSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
class ChapterDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Chapter.objects.all()
    serializer_class = ChapterSerializer
   # permission_classes = [permissions.IsAuthenticated]
   
class CourseChapterList(generics.ListAPIView):
    serializer_class = ChapterSerializer

    def get_queryset(self):
        course_id = self.kwargs['course_id']
        course = models.Course.objects.get(pk=course_id)
        # Only return approved chapters
        return models.Chapter.objects.filter(course=course, is_approved=True)
    
class CourseChapterDetail(generics.RetrieveAPIView):
    serializer_class = ChapterSerializer

    def get_object(self):
        course_id = self.kwargs['course_id']
        chapter_id = self.kwargs['pk']
        return models.Chapter.objects.get(course__id=course_id, id=chapter_id)
    
class BranchList(generics.ListCreateAPIView):
    serializer_class = BranchSerializer

    def get_queryset(self):
        queryset = models.Branch.objects.all()
        department_id = self.request.query_params.get('department')
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        return queryset
   
class InstructorLogin(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        try:
            instructor = Instructor.objects.get(email=email)
            if check_password(password, instructor.password):
                serializer = InstructorSerializer(instructor)
                return Response({'success': True, 'instructor': serializer.data})
            else:
                return Response({'success': False, 'message': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        except Instructor.DoesNotExist:
            return Response({'success': False, 'message': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class EmployeeLogin(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        try:
            employee = models.Employee.objects.get(email=email)
            if check_password(password, employee.password):
                serializer = EmployeeSerializer(employee)
                return Response({'success': True, 'employee': serializer.data})
            else:
                return Response({'success': False, 'message': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        except models.Employee.DoesNotExist:
            return Response({'success': False, 'message': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        
class UploadImageView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, format=None):
        image = request.FILES.get('image')
        if not image:
            return Response({'error': 'No image provided'}, status=status.HTTP_400_BAD_REQUEST)
        # Save the image to MEDIA_ROOT/chapter_images/
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'chapter_images')
        os.makedirs(upload_dir, exist_ok=True)
        image_path = os.path.join('chapter_images', image.name)
        full_path = os.path.join(settings.MEDIA_ROOT, image_path)
        with open(full_path, 'wb+') as destination:
            for chunk in image.chunks():
                destination.write(chunk)
        image_url = settings.MEDIA_URL + image_path
        return Response({'url': request.build_absolute_uri(image_url)}, status=status.HTTP_201_CREATED)
    
class EmployeeCourseRegisteredList(generics.ListCreateAPIView):
    queryset = models.CourseRegistration.objects.all()
    serializer_class = EmployeeCourseRegisteredSerializer
    # permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        employee_id = self.request.query_params.get('employee')
        course_id = self.request.query_params.get('course')
        if employee_id:
            queryset = queryset.filter(employee__id=employee_id)
        if course_id:
            queryset = queryset.filter(course__id=course_id)
        return queryset
    
class EmployeeCourseRegisteredDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.CourseRegistration.objects.all()
    serializer_class = EmployeeCourseRegisteredSerializer
    # permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        employee_id = self.kwargs['pk']
        return models.CourseRegistration.objects.filter(employee__id=employee_id)

class InstructorPhotoUpdate(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def patch(self, request, pk, format=None):
        try:
            instructor = models.Instructor.objects.get(pk=pk)
        except models.Instructor.DoesNotExist:
            return Response({'detail': 'Instructor not found.'}, status=status.HTTP_404_NOT_FOUND)
        image = request.FILES.get('image')
        if not image:
            return Response({'detail': 'No image provided.'}, status=status.HTTP_400_BAD_REQUEST)
        instructor.image = image
        instructor.save()
        serializer = InstructorSerializer(instructor)
        return Response(serializer.data, status=status.HTTP_200_OK)

class EmployeePhotoUpdate(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def patch(self, request, pk, format=None):
        try:
            employee = models.Employee.objects.get(pk=pk)
        except models.Employee.DoesNotExist:
            return Response({'detail': 'Employee not found.'}, status=status.HTTP_404_NOT_FOUND)
        image = request.FILES.get('image')
        if not image:
            return Response({'detail': 'No image provided.'}, status=status.HTTP_400_BAD_REQUEST)
        employee.image = image
        employee.save()
        serializer = EmployeeSerializer(employee)
        return Response(serializer.data, status=status.HTTP_200_OK)

class CourseRatingListCreate(generics.ListCreateAPIView):
    queryset = models.CourseRating.objects.all()
    serializer_class = CourseRatingSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        course_id = self.request.query_params.get('course')
        employee_id = self.request.query_params.get('employee')
        if course_id:
            queryset = queryset.filter(course__id=course_id)
        if employee_id:
            queryset = queryset.filter(employee__id=employee_id)
        return queryset

class CourseRatingDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.CourseRating.objects.all()
    serializer_class = CourseRatingSerializer

class QuizListCreate(generics.ListCreateAPIView):
    queryset = models.Quiz.objects.all()
    serializer_class = QuizSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        chapter_id = self.request.query_params.get('chapter')
        if chapter_id:
            queryset = queryset.filter(chapter__id=chapter_id)
        return queryset

class QuizDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Quiz.objects.all()
    serializer_class = QuizSerializer

class QuizQuestionListCreate(generics.ListCreateAPIView):
    queryset = models.QuizQuestion.objects.all()
    serializer_class = QuizQuestionSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        quiz_id = self.request.query_params.get('quiz')
        if quiz_id:
            queryset = queryset.filter(quiz__id=quiz_id)
        return queryset

class QuizQuestionDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.QuizQuestion.objects.all()
    serializer_class = QuizQuestionSerializer

class QuizChoiceListCreate(generics.ListCreateAPIView):
    queryset = models.QuizChoice.objects.all()
    serializer_class = QuizChoiceSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        question_id = self.request.query_params.get('question')
        if question_id:
            queryset = queryset.filter(question__id=question_id)
        return queryset

class QuizChoiceDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.QuizChoice.objects.all()
    serializer_class = QuizChoiceSerializer

class EmployeeQuizAttemptListCreate(generics.ListCreateAPIView):
    queryset = models.EmployeeQuizAttempt.objects.all()
    serializer_class = EmployeeQuizAttemptSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        quiz_id = self.request.query_params.get('quiz')
        employee_id = self.request.query_params.get('employee')
        if quiz_id:
            queryset = queryset.filter(quiz__id=quiz_id)
        if employee_id:
            queryset = queryset.filter(employee__id=employee_id)
        return queryset

class EmployeeQuizAttemptDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.EmployeeQuizAttempt.objects.all()
    serializer_class = EmployeeQuizAttemptSerializer

class EmployeeQuizAnswerListCreate(generics.ListCreateAPIView):
    queryset = models.EmployeeQuizAnswer.objects.all()
    serializer_class = EmployeeQuizAnswerSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        attempt_id = self.request.query_params.get('attempt')
        question_id = self.request.query_params.get('question')
        if attempt_id:
            queryset = queryset.filter(attempt__id=attempt_id)
        if question_id:
            queryset = queryset.filter(question__id=question_id)
        return queryset

class EmployeeQuizAnswerDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.EmployeeQuizAnswer.objects.all()
    serializer_class = EmployeeQuizAnswerSerializer

class QuizFullCreateView(generics.CreateAPIView):
    queryset = models.Quiz.objects.all()
    serializer_class = QuizFullSerializer
    # permission_classes = [permissions.IsAuthenticated]

# Bulk delete EmployeeQuizAnswer by attempt id
@api_view(['DELETE'])
def delete_employee_quiz_answers_by_attempt(request):
    attempt_id = request.query_params.get('attempt')
    if not attempt_id:
        return Response({'detail': 'Missing attempt id.'}, status=status.HTTP_400_BAD_REQUEST)
    deleted, _ = EmployeeQuizAnswer.objects.filter(attempt_id=attempt_id).delete()
    return Response({'deleted': deleted}, status=status.HTTP_200_OK)

# API endpoint for verifying a single answer (for frontend or batch grading)
@api_view(['POST'])
def verify_quiz_answer(request):
    """
    Expects: {
        'question_id': int,
        'answer_text': str (for fill_in_blank/identification),
        'selected_choice': int (for multiple_choice, optional)
    }
    Returns: {'is_correct': bool}
    """
    question_id = request.data.get('question_id')
    answer_text = request.data.get('answer_text', None)
    selected_choice = request.data.get('selected_choice', None)
    try:
        question = QuizQuestion.objects.get(id=question_id)
    except QuizQuestion.DoesNotExist:
        return Response({'error': 'Question not found.'}, status=404)
    is_correct = False
    if question.question_type == 'multiple_choice':
        if selected_choice is not None:
            is_correct = question.choices.filter(id=selected_choice, is_correct=True).exists()
    elif question.question_type in ['fill_in_blank', 'identification']:
        if question.correct_answer is not None and answer_text is not None:
            if question.case_sensitive:
                is_correct = answer_text == question.correct_answer
            else:
                is_correct = answer_text.strip().lower() == question.correct_answer.strip().lower()
    return Response({'is_correct': is_correct})

class CourseEditRequestListCreate(generics.ListCreateAPIView):
    queryset = CourseEditRequest.objects.all()
    serializer_class = CourseEditRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        # Optionally filter by course or status
        course_id = self.request.query_params.get('course')
        status = self.request.query_params.get('status')
        qs = CourseEditRequest.objects.all()
        if course_id:
            qs = qs.filter(course_id=course_id)
        if status:
            qs = qs.filter(status=status)
        return qs.order_by('-date_requested')

    def perform_create(self, serializer):
        serializer.save(status='pending')

class CourseEditRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseEditRequest.objects.all()
    serializer_class = CourseEditRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

class CourseDeleteRequestListCreate(generics.ListCreateAPIView):
    queryset = CourseDeleteRequest.objects.all()
    serializer_class = CourseDeleteRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        # Optionally filter by instructor or course
        queryset = super().get_queryset()
        instructor_id = self.request.query_params.get('requested_by')
        course_id = self.request.query_params.get('course')
        if instructor_id:
            queryset = queryset.filter(requested_by_id=instructor_id)
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        return queryset

    def perform_create(self, serializer):
        # Prevent duplicate pending delete requests for the same course
        course = serializer.validated_data['course']
        requested_by = serializer.validated_data['requested_by']
        if CourseDeleteRequest.objects.filter(course=course, status='pending').exists():
            raise serializers.ValidationError('A pending delete request already exists for this course.')
        serializer.save()

class CourseDeleteRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseDeleteRequest.objects.all()
    serializer_class = CourseDeleteRequestSerializer
    parser_classes = (MultiPartParser, FormParser)
    
class ChapterEditRequestListCreate(generics.ListCreateAPIView):
    queryset = ChapterEditRequest.objects.all()
    serializer_class = ChapterEditRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        # Optionally filter by chapter or status
        chapter_id = self.request.query_params.get('chapter')
        status = self.request.query_params.get('status')
        qs = ChapterEditRequest.objects.all()
        if chapter_id:
            qs = qs.filter(chapter_id=chapter_id)
        if status:
            qs = qs.filter(status=status)
        return qs.order_by('-date_requested')

    def perform_create(self, serializer):
        serializer.save(status='pending')

class ChapterEditRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = ChapterEditRequest.objects.all()
    serializer_class = ChapterEditRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

# Chapter Delete Request API
class ChapterDeleteRequestListCreate(generics.ListCreateAPIView):
    queryset = ChapterDeleteRequest.objects.all()
    serializer_class = ChapterDeleteRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        # Optionally filter by instructor or chapter
        queryset = super().get_queryset()
        instructor_id = self.request.query_params.get('requested_by')
        chapter_id = self.request.query_params.get('chapter')
        if instructor_id:
            queryset = queryset.filter(requested_by_id=instructor_id)
        if chapter_id:
            queryset = queryset.filter(chapter_id=chapter_id)
        return queryset

    def perform_create(self, serializer):
        # Prevent duplicate pending delete requests for the same chapter
        chapter = serializer.validated_data['chapter']
        if ChapterDeleteRequest.objects.filter(chapter=chapter, status='pending').exists():
            raise serializers.ValidationError('A pending delete request already exists for this chapter.')
        serializer.save()

class ChapterDeleteRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = ChapterDeleteRequest.objects.all()
    serializer_class = ChapterDeleteRequestSerializer
    parser_classes = (MultiPartParser, FormParser)
    
# Quiz Edit Request API
class QuizEditRequestListCreate(generics.ListCreateAPIView):
    queryset = QuizEditRequest.objects.all()
    serializer_class = QuizEditRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        return QuizEditRequest.objects.all()

    def perform_create(self, serializer):
        serializer.save()

class QuizEditRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = QuizEditRequest.objects.all()
    serializer_class = QuizEditRequestSerializer
    parser_classes = (MultiPartParser, FormParser)
    
class QuizDeleteRequestListCreate(generics.ListCreateAPIView):
    queryset = QuizDeleteRequest.objects.all()
    serializer_class = QuizDeleteRequestSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        return QuizDeleteRequest.objects.all()

    def perform_create(self, serializer):
        serializer.save()

class QuizDeleteRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = QuizDeleteRequest.objects.all()
    serializer_class = QuizDeleteRequestSerializer
    parser_classes = (MultiPartParser, FormParser)