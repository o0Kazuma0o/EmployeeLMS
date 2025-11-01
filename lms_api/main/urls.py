from django.urls import path
from . import views
from .views import verify_quiz_answer, delete_employee_quiz_answers_by_attempt

urlpatterns = [
    path('employee-login/', views.EmployeeLogin.as_view()),
    path('instructor-login/', views.InstructorLogin.as_view()),
    # Course Rating
    path('course-rating/', views.CourseRatingListCreate.as_view()),
    path('course-rating/<int:pk>/', views.CourseRatingDetail.as_view()),
    
    # Instructor side
    path('instructor/', views.InstructorList.as_view()),
    path('instructor-dashboard/<int:pk>/', views.InstructorDashboard.as_view()),
    path('instructor/<int:pk>/', views.InstructorDetail.as_view()),
    path('instructor/<int:pk>/update-photo/', views.InstructorPhotoUpdate.as_view()),
    path('department/', views.DepartmentList.as_view()),
    path('department/<int:pk>/', views.DepartmentDetail.as_view()),
    path('course/', views.CourseList.as_view()),
    path('course/<int:pk>/', views.CourseDetail.as_view()),
    path('course-chapter/<int:course_id>/', views.CourseChapterList.as_view()),
    path('chapter/', views.ChapterList.as_view()),
    path('chapter/<int:pk>/', views.ChapterDetail.as_view()),
    path('upload-image/', views.UploadImageView.as_view(), name='upload-image'),
    
    
    # Employee side
    path('employee/', views.EmployeeList.as_view()),
    path('employee/<int:pk>/', views.EmployeeDetail.as_view()),
    path('employee-course-registered/', views.EmployeeCourseRegisteredList.as_view()),
    path('employee/<int:pk>/update-photo/', views.EmployeePhotoUpdate.as_view()),
    
    # Admin Side
    path('branch/', views.BranchList.as_view()),
    path('branch/<int:pk>/', views.BranchDetail.as_view()),
    # Course Edit Requests
    path('course-edit-request/', views.CourseEditRequestListCreate.as_view()),
    path('course-edit-request/<int:pk>/', views.CourseEditRequestDetail.as_view()),
    # Course Delete Requests
    path('course-delete-request/', views.CourseDeleteRequestListCreate.as_view()),
    path('course-delete-request/<int:pk>/', views.CourseDeleteRequestDetail.as_view()),
    # Chapter Edit Requests
    path('chapter-edit-request/', views.ChapterEditRequestListCreate.as_view()),
    path('chapter-edit-request/<int:pk>/', views.ChapterEditRequestDetail.as_view()),
    # Chapter Delete Requests
    path('chapter-delete-request/', views.ChapterDeleteRequestListCreate.as_view()),
    path('chapter-delete-request/<int:pk>/', views.ChapterDeleteRequestDetail.as_view()),
    
    # Quiz Edit Requests
    path('quiz-edit-request/', views.QuizEditRequestListCreate.as_view()),
    path('quiz-edit-request/<int:pk>/', views.QuizEditRequestDetail.as_view()),
    # Quiz Delete Requests
    path('quiz-delete-request/', views.QuizDeleteRequestListCreate.as_view()),
    path('quiz-delete-request/<int:pk>/', views.QuizDeleteRequestDetail.as_view()),
    
    # Quiz endpoints
    path('quiz/', views.QuizListCreate.as_view()),
    path('quiz/<int:pk>/', views.QuizDetail.as_view()),
    path('quiz-question/', views.QuizQuestionListCreate.as_view()),
    path('quiz-question/<int:pk>/', views.QuizQuestionDetail.as_view()),
    path('quiz-choice/', views.QuizChoiceListCreate.as_view()),
    path('quiz-choice/<int:pk>/', views.QuizChoiceDetail.as_view()),
    path('employee-quiz-attempt/', views.EmployeeQuizAttemptListCreate.as_view()),
    path('employee-quiz-attempt/<int:pk>/', views.EmployeeQuizAttemptDetail.as_view()),
    path('employee-quiz-answer/', views.EmployeeQuizAnswerListCreate.as_view()),
    path('employee-quiz-answer/<int:pk>/', views.EmployeeQuizAnswerDetail.as_view()),
    path('quiz-full/', views.QuizFullCreateView.as_view()),
    path('quiz-verify-answer/', verify_quiz_answer),
    path('employee-quiz-answer/delete_by_attempt/', delete_employee_quiz_answers_by_attempt),
]