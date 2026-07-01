from django.urls import path
from .views import UserLoginView, UserLogoutView, DashboardView
from .views import *

urlpatterns = [
    path("", DashboardView.as_view(), name="home"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),


    # Country
    path('countries/', CountryListView.as_view(), name='country_list'),
    path('country/add/', CountryCreateView.as_view(), name='country_add'),
    path('country/<int:pk>/edit/', CountryUpdateView.as_view(), name='country_edit'),
    path('country/<int:pk>/delete/', CountryDeleteView.as_view(), name='country_delete'),
    path('country/<int:pk>/', CountryDetailView.as_view(), name='country_detail'),

    # University
    path('universities/', UniversityListView.as_view(), name='university_list'),
    path('university/add/', UniversityCreateView.as_view(), name='university_add'),
    path('university/<int:pk>/edit/', UniversityUpdateView.as_view(), name='university_edit'),
    path('university/<int:pk>/delete/', UniversityDeleteView.as_view(), name='university_delete'),
    path('university/<int:pk>/', UniversityDetailView.as_view(), name='university_detail'),

    # Participant
    path('participants/', ParticipantListView.as_view(), name='participant_list'),
    path('participant/add/', ParticipantCreateView.as_view(), name='participant_add'),
    path('participant/<int:pk>/', ParticipantDetailView.as_view(), name='participant_detail'),
    path('participant/<int:pk>/edit/', ParticipantUpdateView.as_view(), name='participant_edit'),
    path('participant/<int:pk>/delete/', ParticipantDeleteView.as_view(), name='participant_delete'),

    # Meeting
    path('meetings/', MeetingListView.as_view(), name='meeting_list'),
    path('meeting/add/', MeetingCreateView.as_view(), name='meeting_add'),
    path('meeting/<int:pk>/', MeetingDetailView.as_view(), name='meeting_detail'),
    path('meeting/<int:pk>/edit/', MeetingUpdateView.as_view(), name='meeting_edit'),
    path('meeting/<int:pk>/delete/', MeetingDeleteView.as_view(), name='meeting_delete'),


        path("meeting/<int:meeting_id>/attendance/", mark_attendance, name="mark_attendance"),
        path('attendance-report/', AttendanceReportView.as_view(), name='attendance_report'),

    # Organisation — Executive Board
    path('executive-board/', ExecutiveBoardListView.as_view(), name='executive_board'),
    path('executive-board/add/', ExecutiveBoardCreateView.as_view(), name='executive_board_add'),
    path('executive-board/<int:pk>/', ExecutiveBoardDetailView.as_view(), name='executive_board_detail'),
    path('executive-board/<int:pk>/edit/', ExecutiveBoardUpdateView.as_view(), name='executive_board_edit'),
    path('executive-board/<int:pk>/delete/', ExecutiveBoardDeleteView.as_view(), name='executive_board_delete'),

    # Organisation — Departments
    path('departments/', DepartmentListView.as_view(), name='department_list'),
    path('department/add/', DepartmentCreateView.as_view(), name='department_add'),
    path('department/<int:pk>/', DepartmentDetailView.as_view(), name='department_detail'),
    path('department/<int:pk>/edit/', DepartmentUpdateView.as_view(), name='department_edit'),
    path('department/<int:pk>/delete/', DepartmentDeleteView.as_view(), name='department_delete'),

]