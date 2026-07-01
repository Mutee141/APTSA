from django.contrib import admin
from .models import Country, Participant, University_Name, Meeting, AttendanceDetail, ExecutiveBoard, Department


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(University_Name)
class University_NameAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'email',
        'contact_number',
        'whatsapp_number',
        'country',
        'university',
        'semester',

        'created_at',
    )
    list_filter = ('country', 'university', 'created_at')
    search_fields = (
        'name',
        'email',
        'contact_number',
        'whatsapp_number',
        'country__name',
    )
    ordering = ('name',)

    autocomplete_fields = (
        'country',
        'university',
    )



@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'meeting_title',
        'meeting_date',
        'meeting_time',
        'created_at'
    )
    list_filter = ('meeting_date',)
    search_fields = ('meeting_title',)
    filter_horizontal = ('participants',)



@admin.register(AttendanceDetail)
class AttendanceDetailAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'meeting',
        'participant',
        'attendance_status',
        'created_at',
    )

    list_filter = (
        'attendance_status',
        'meeting',
        'created_at',
    )

    search_fields = (
        'meeting__meeting_title',
        'participant__name',
        'participant__email',
    )

    autocomplete_fields = (
        'meeting',
        'participant',
    )

    readonly_fields = (
        'created_at',
    )

    ordering = (
        '-created_at',
    )


@admin.register(ExecutiveBoard)
class ExecutiveBoardAdmin(admin.ModelAdmin):
    list_display = ('id', 'role_name', 'member', 'created_at')
    search_fields = ('role_name', 'member__name')
    autocomplete_fields = ('member',)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'head', 'created_at')
    search_fields = ('name', 'head__name')
    filter_horizontal = ('members',)
    autocomplete_fields = ('head',)
