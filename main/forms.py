from django import forms
from .models import Country, University_Name, Participant, Meeting, AttendanceDetail, ExecutiveBoard, Department


class CountryForm(forms.ModelForm):
    class Meta:
        model = Country
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class UniversityNameForm(forms.ModelForm):
    class Meta:
        model = University_Name
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ParticipantForm(forms.ModelForm):
    class Meta:
        model = Participant
        fields = [
            'name',
            'email',
            'contact_number',
            'whatsapp_number',
            'country',
            'university',
            'semester',
            'status',
            'is_active',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control'}),
            'whatsapp_number': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.Select(attrs={'class': 'form-control'}),
            'university': forms.Select(attrs={'class': 'form-control'}),
            'semester': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input', 'style': 'margin-left: 10px;'}),
        }


class MeetingForm(forms.ModelForm):
    class Meta:
        model = Meeting
        fields = [
            'meeting_title',
            'meeting_date',
            'meeting_time',
            'status',
            'meeting_link',
            'participants',
            'remarks',
        ]
        widgets = {
            'meeting_title': forms.TextInput(attrs={'class': 'form-control'}),
            'meeting_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'meeting_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'meeting_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'participants': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        
    def clean_meeting_date(self):
        from datetime import date
        meeting_date = self.cleaned_data.get('meeting_date')
        if meeting_date and meeting_date < date.today():
            raise forms.ValidationError("Meeting date cannot be in the past.")
        return meeting_date


class AttendanceDetailForm(forms.ModelForm):
    class Meta:
        model = AttendanceDetail
        fields = [
            'meeting',
            'participant',
            'attendance_status',
            'remarks',
        ]
        widgets = {
            'meeting': forms.Select(attrs={'class': 'form-control'}),
            'participant': forms.Select(attrs={'class': 'form-control'}),
            'attendance_status': forms.Select(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ExecutiveBoardForm(forms.ModelForm):
    class Meta:
        model = ExecutiveBoard
        fields = ['role_name', 'member']
        widgets = {
            'role_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. President, Vice President…',
            }),
            'member': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'role_name': 'Role / Position',
            'member': 'Assigned Member',
        }


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'head', 'members']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Internal Affairs',
            }),
            'head': forms.Select(attrs={'class': 'form-control'}),
            'members': forms.SelectMultiple(attrs={
                'class': 'form-control',
                'size': '6',
            }),
        }
        labels = {
            'name': 'Department Name',
            'head': 'Department Head',
            'members': 'Department Members',
        }
        help_texts = {
            'members': 'Hold Ctrl (or Cmd on Mac) to select multiple members.',
        }