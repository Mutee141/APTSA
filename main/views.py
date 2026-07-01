from django.urls import reverse_lazy
from django.views.generic import (
    ListView, CreateView, UpdateView, DeleteView, DetailView
)

from .models import Country, University_Name, Participant, Meeting, ExecutiveBoard, Department
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.utils import timezone



class UserLoginView(LoginView):
    template_name = "auth/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return "/dashboard/"
    
class UserLogoutView(LogoutView):
    next_page = "/login/"



class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        from .models import Country, University_Name, Participant, Meeting, ExecutiveBoard, Department, AttendanceDetail
        from django.db.models import Count, Q
        from django.db.models.functions import TruncMonth
        import datetime
        from django.utils import timezone

        current_month = timezone.now().month
        current_year = timezone.now().year
        
        try:
            sel_month = int(self.request.GET.get('month', 0))
        except ValueError:
            sel_month = 0
            
        try:
            sel_year = int(self.request.GET.get('year', current_year))
        except ValueError:
            sel_year = current_year

        context["sel_month"] = sel_month
        context["sel_year"] = sel_year

        # Base filters
        meeting_filter = Q(meeting_date__year=sel_year) if sel_year else Q()
        if sel_month != 0:
            meeting_filter &= Q(meeting_date__month=sel_month)
            
        att_filter = Q(meeting__meeting_date__year=sel_year) if sel_year else Q()
        if sel_month != 0:
            att_filter &= Q(meeting__meeting_date__month=sel_month)

        context["country_count"] = Country.objects.count()
        context["university_count"] = University_Name.objects.count()
        context["participant_count"] = Participant.objects.count()
        
        context["meeting_count"] = Meeting.objects.filter(meeting_filter).count()
        context["total_attendees"] = AttendanceDetail.objects.filter(att_filter, attendance_status='ATTENDED').count()
        context["total_absentees"] = AttendanceDetail.objects.filter(att_filter, attendance_status='NOT_ATTENDED').count()
        context["participant_count"] = context["total_attendees"] + context["total_absentees"]
        
        context["meetings_this_month"] = Meeting.objects.filter(meeting_date__month=current_month, meeting_date__year=current_year).count()
        
        participant_att_filter = Q(attendance_details__meeting__meeting_date__year=sel_year) if sel_year else Q()
        if sel_month != 0:
            participant_att_filter &= Q(attendance_details__meeting__meeting_date__month=sel_month)
        
        most_absent_participant = Participant.objects.annotate(
            absent_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='NOT_ATTENDED') & participant_att_filter)
        ).order_by('-absent_count', 'name').first()
        context["most_absent_participant"] = most_absent_participant

        # Breakdown by Country and University
        country_breakdown = Country.objects.annotate(
            attended_count=Count('participants__attendance_details', filter=Q(participants__attendance_details__attendance_status='ATTENDED') & Q(participants__attendance_details__meeting__meeting_date__year=sel_year) & (Q(participants__attendance_details__meeting__meeting_date__month=sel_month) if sel_month != 0 else Q()))
        ).filter(attended_count__gt=0).order_by('-attended_count')
        context["country_breakdown"] = country_breakdown

        university_breakdown = University_Name.objects.annotate(
            attended_count=Count('university__attendance_details', filter=Q(university__attendance_details__attendance_status='ATTENDED') & Q(university__attendance_details__meeting__meeting_date__year=sel_year) & (Q(university__attendance_details__meeting__meeting_date__month=sel_month) if sel_month != 0 else Q()))
        ).filter(attended_count__gt=0).order_by('-attended_count')
        context["university_breakdown"] = university_breakdown

        # Details tables
        context["attended_participants_details"] = AttendanceDetail.objects.filter(att_filter, attendance_status='ATTENDED').select_related('participant', 'participant__country', 'participant__university', 'meeting').order_by('-meeting__meeting_date')
        context["absent_participants_details"] = AttendanceDetail.objects.filter(att_filter, attendance_status='NOT_ATTENDED').select_related('participant', 'participant__country', 'participant__university', 'meeting').order_by('-meeting__meeting_date')

        # Charts and stats
        meeting_stats = Meeting.objects.filter(meeting_filter).annotate(
            attended_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='ATTENDED')),
            absent_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='NOT_ATTENDED'))
        ).order_by('meeting_date')
        context["meeting_stats"] = meeting_stats
        
        monthly_stats = Meeting.objects.filter(meeting_date__year=sel_year).annotate(month=TruncMonth('meeting_date')).values('month').annotate(
            attended_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='ATTENDED')),
            absent_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='NOT_ATTENDED')),
            meeting_count=Count('id', distinct=True)
        ).order_by('month')
        
        context['monthly_chart_labels'] = [stat['month'].strftime('%b %Y') if stat['month'] else 'Unknown' for stat in monthly_stats]
        context['monthly_chart_attended'] = [stat['attended_count'] for stat in monthly_stats]
        context['monthly_chart_absent'] = [stat['absent_count'] for stat in monthly_stats]
        context['monthly_chart_meetings'] = [stat['meeting_count'] for stat in monthly_stats]
        
        context["upcoming_meetings"] = Meeting.objects.filter(meeting_date__gte=timezone.now().date()).order_by('meeting_date', 'meeting_time')[:5]
        context["recent_participants"] = Participant.objects.order_by('-created_at')[:5]
        
        context["executive_board"] = ExecutiveBoard.objects.all().order_by('id')
        context["departments"] = Department.objects.prefetch_related('members').all().order_by('id')

        return context


class CountryListView(ListView):
    model = Country
    template_name = "country/country_list.html"
    context_object_name = "countries"
    paginate_by = 10


class CountryCreateView(SuccessMessageMixin, CreateView):
    model = Country
    fields = ['name']
    template_name = "country/country_form.html"
    success_url = reverse_lazy('country_list')
    success_message = "Country created successfully!"


class CountryUpdateView(SuccessMessageMixin, UpdateView):
    model = Country
    fields = ['name']
    template_name = "country/country_form.html"
    success_url = reverse_lazy('country_list')
    success_message = "Country updated successfully!"


class CountryDeleteView(DeleteView):
    model = Country
    template_name = "country/country_confirm_delete.html"
    success_url = reverse_lazy('country_list')


class CountryDetailView(DetailView):
    model = Country
    template_name = "country/country_detail.html"
    context_object_name = "country"




class UniversityListView(ListView):
    model = University_Name
    template_name = "university/university_list.html"
    context_object_name = "universities"
    paginate_by = 10


class UniversityCreateView(SuccessMessageMixin, CreateView):
    model = University_Name
    fields = ['name']
    template_name = "university/university_form.html"
    success_url = reverse_lazy('university_list')
    success_message = "University added successfully!"


class UniversityUpdateView(SuccessMessageMixin, UpdateView):
    model = University_Name
    fields = ['name']
    template_name = "university/university_form.html"
    success_url = reverse_lazy('university_list')
    success_message = "University updated successfully!"


class UniversityDeleteView(DeleteView):
    model = University_Name
    template_name = "university/university_confirm_delete.html"
    success_url = reverse_lazy('university_list')


class UniversityDetailView(DetailView):
    model = University_Name
    template_name = "university/university_detail.html"
    context_object_name = "university"



class ParticipantListView(ListView):
    model = Participant
    template_name = "participant/participant_list.html"
    context_object_name = "participants"
    paginate_by = 10
    
    def get_queryset(self):
        queryset = super().get_queryset()
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) | 
                Q(email__icontains=search_query) |
                Q(country__name__icontains=search_query)
            )
        return queryset


class ParticipantDetailView(DetailView):
    model = Participant
    template_name = "participant/participant_detail.html"
    context_object_name = "participant"


class ParticipantCreateView(SuccessMessageMixin, CreateView):
    model = Participant
    fields = [
        'name', 'email', 'contact_number', 'whatsapp_number',
        'country', 'university', 'semester'
    ]
    template_name = "participant/participant_form.html"
    success_url = reverse_lazy('participant_list')
    success_message = "Participant created successfully!"


class ParticipantUpdateView(SuccessMessageMixin, UpdateView):
    model = Participant
    fields = [
        'name', 'email', 'contact_number', 'whatsapp_number',
        'country', 'university', 'semester'
    ]
    template_name = "participant/participant_form.html"
    success_url = reverse_lazy('participant_list')
    success_message = "Participant updated successfully!"


class ParticipantDeleteView(DeleteView):
    model = Participant
    template_name = "participant/participant_confirm_delete.html"
    success_url = reverse_lazy('participant_list')



class MeetingListView(ListView):
    model = Meeting
    template_name = "meeting/meeting_list.html"
    context_object_name = "meetings"
    paginate_by = 10

    def get_queryset(self):
        from django.db.models import Count, Q
        queryset = super().get_queryset()
        
        month = self.request.GET.get('month')
        year = self.request.GET.get('year')
        
        if year and year.isdigit():
            queryset = queryset.filter(meeting_date__year=int(year))
        if month and month.isdigit() and int(month) != 0:
            queryset = queryset.filter(meeting_date__month=int(month))
            
        return queryset.annotate(
            attended_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='ATTENDED')),
            absent_count=Count('attendance_details', filter=Q(attendance_details__attendance_status='NOT_ATTENDED'))
        )


class MeetingDetailView(DetailView):
    model = Meeting
    template_name = "meeting/meeting_detail.html"
    context_object_name = "meeting"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        meeting = self.object
        existing_attendance = {
            a.participant_id: a
            for a in meeting.attendance_details.all()
        }
        participant_data = []
        for p in meeting.participants.all():
            participant_data.append({
                'participant': p,
                'attendance': existing_attendance.get(p.id)
            })
        context['participant_data'] = participant_data
        return context


class MeetingCreateView(SuccessMessageMixin, CreateView):
    model = Meeting
    fields = [
        'meeting_title',
        'meeting_date',
        'meeting_time',
        'participants',
        'remarks'
    ]
    template_name = "meeting/meeting_form.html"
    success_url = reverse_lazy('meeting_list')


class MeetingUpdateView(SuccessMessageMixin, UpdateView):
    model = Meeting
    fields = [
        'meeting_title',
        'meeting_date',
        'meeting_time',
        'participants',
        'remarks'
    ]
    template_name = "meeting/meeting_form.html"
    success_url = reverse_lazy('meeting_list')
    success_message = "Meeting updated successfully!"


class MeetingDeleteView(DeleteView):


    model = Meeting
    template_name = "meeting/meeting_confirm_delete.html"
    success_url = reverse_lazy('meeting_list')            







from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_http_methods
from .models import Meeting, AttendanceDetail


@require_http_methods(["GET", "POST"])
def mark_attendance(request, meeting_id):
    meeting = get_object_or_404(Meeting, id=meeting_id)

    participants = meeting.participants.all()

    if request.method == "POST":
        for participant in participants:
            status = request.POST.get(f"status_{participant.id}")

            if status:
                AttendanceDetail.objects.update_or_create(
                    meeting=meeting,
                    participant=participant,
                    defaults={
                        "attendance_status": status,
                        "remarks": request.POST.get(f"remarks_{participant.id}", "")
                    }
                )

        return redirect("meeting_list")

    # existing attendance map (for editing)
    existing_attendance = {
        a.participant_id: a
        for a in meeting.attendance_details.all()
    }

    participant_data = []
    for p in participants:
        participant_data.append({
            'participant': p,
            'attendance': existing_attendance.get(p.id)
        })

    context = {
        "meeting": meeting,
        "participant_data": participant_data
    }

    return render(request, "meeting/mark_attendance.html", context)    


# ============ EXECUTIVE BOARD VIEWS ============
class ExecutiveBoardListView(LoginRequiredMixin, ListView):
    model = ExecutiveBoard
    template_name = "organisation/executive_board.html"
    context_object_name = "executive_board"
    ordering = ['id']


class ExecutiveBoardDetailView(LoginRequiredMixin, DetailView):
    model = ExecutiveBoard
    template_name = "organisation/executive_board_detail.html"
    context_object_name = "role"


class ExecutiveBoardCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = ExecutiveBoard
    form_class = None
    template_name = "organisation/executive_board_form.html"
    success_url = reverse_lazy('executive_board')
    success_message = "Role added to Executive Board successfully!"

    def get_form_class(self):
        from .forms import ExecutiveBoardForm
        return ExecutiveBoardForm


class ExecutiveBoardUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = ExecutiveBoard
    form_class = None
    template_name = "organisation/executive_board_form.html"
    success_url = reverse_lazy('executive_board')
    success_message = "Executive Board role updated successfully!"

    def get_form_class(self):
        from .forms import ExecutiveBoardForm
        return ExecutiveBoardForm


class ExecutiveBoardDeleteView(LoginRequiredMixin, DeleteView):
    model = ExecutiveBoard
    template_name = "organisation/executive_board_confirm_delete.html"
    success_url = reverse_lazy('executive_board')


# ============ DEPARTMENT VIEWS ============
class DepartmentListView(LoginRequiredMixin, ListView):
    model = Department
    template_name = "organisation/department_list.html"
    context_object_name = "departments"
    ordering = ['id']

    def get_queryset(self):
        return Department.objects.prefetch_related('members').select_related('head').order_by('id')


class DepartmentDetailView(LoginRequiredMixin, DetailView):
    model = Department
    template_name = "organisation/department_detail.html"
    context_object_name = "department"

    def get_queryset(self):
        return Department.objects.prefetch_related('members').select_related('head')


class DepartmentCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Department
    form_class = None
    template_name = "organisation/department_form.html"
    success_url = reverse_lazy('department_list')
    success_message = "Department created successfully!"

    def get_form_class(self):
        from .forms import DepartmentForm
        return DepartmentForm


class DepartmentUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Department
    form_class = None
    template_name = "organisation/department_form.html"
    success_url = reverse_lazy('department_list')
    success_message = "Department updated successfully!"

    def get_form_class(self):
        from .forms import DepartmentForm
        return DepartmentForm


class DepartmentDeleteView(LoginRequiredMixin, DeleteView):
    model = Department
    template_name = "organisation/department_confirm_delete.html"
    success_url = reverse_lazy('department_list')

class AttendanceReportView(LoginRequiredMixin, ListView):
    model = AttendanceDetail
    template_name = "meeting/attendance_report.html"
    context_object_name = "attendance_records"
    paginate_by = 20

    def get_queryset(self):
        from django.db.models import Q
        queryset = super().get_queryset().select_related('participant', 'participant__country', 'participant__university', 'meeting')
        
        status = self.request.GET.get('status')
        if status in ['ATTENDED', 'NOT_ATTENDED']:
            queryset = queryset.filter(attendance_status=status)
            
        month = self.request.GET.get('month')
        year = self.request.GET.get('year')
        
        if year and year.isdigit():
            queryset = queryset.filter(meeting__meeting_date__year=int(year))
        if month and month.isdigit() and int(month) != 0:
            queryset = queryset.filter(meeting__meeting_date__month=int(month))
            
        return queryset.order_by('-meeting__meeting_date', 'participant__name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status'] = self.request.GET.get('status', '')
        context['sel_month'] = self.request.GET.get('month', '0')
        context['sel_year'] = self.request.GET.get('year', '')
        return context
