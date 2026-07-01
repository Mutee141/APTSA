from django.db import models


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'Country'

    def __str__(self):
        return self.name


class University_Name(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'University_Name'

    def __str__(self):
        return self.name


class Participant(models.Model):
    SEMESTER_STATUS_CHOICES = [
            ('1', '1'),
            ('2', '2'),
            ('3', '3'),
            ('4', '4'),
            ('5', '5'),
            ('6', '6'),
            ('7', '7'),
            ('8', '8'),
            ('9', '9'),
            ('10', '10'),
        ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Alumni', 'Alumni'),
        ('Dropped', 'Dropped'),
    ]
    
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    contact_number = models.CharField(max_length=20)
    whatsapp_number = models.CharField(max_length=20, blank=True, null=True)
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='participants'
    )

    university = models.ForeignKey(
        University_Name,
        on_delete=models.CASCADE,
        related_name='university',
        null=True,
        blank=True
    )

    semester = models.CharField(
        max_length=30,
        choices=SEMESTER_STATUS_CHOICES,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'Participant'

    def __str__(self):
        country = self.country.name if self.country else ""
        university = self.university.name if self.university else ""
        return f"{self.name} - {country} - {university}"

class Meeting(models.Model):
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Ongoing', 'Ongoing'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    meeting_title = models.CharField(max_length=255)
    meeting_date = models.DateField()
    meeting_time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    meeting_link = models.URLField(max_length=500, blank=True, null=True)

    participants = models.ManyToManyField(
        Participant,
        related_name='meetings'
    )

    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'Meeting'

    def __str__(self):
        return self.meeting_title
    

class AttendanceDetail(models.Model):
    ATTENDANCE_STATUS_CHOICES = [
        ('ATTENDED', 'Attended'),
        ('NOT_ATTENDED', 'Not_Attended'),
        
    ]

    meeting = models.ForeignKey(
        Meeting,
        on_delete=models.CASCADE,
        related_name='attendance_details'
    )

    participant = models.ForeignKey(
        Participant,
        on_delete=models.CASCADE,
        related_name='attendance_details'
    )

    attendance_status = models.CharField(
        max_length=30,
        choices=ATTENDANCE_STATUS_CHOICES
    )

    remarks = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'AttendanceDetail'
        unique_together = ('meeting', 'participant')

    def __str__(self):
        return f"{self.meeting.meeting_title} - {self.participant.name}"


class ExecutiveBoard(models.Model):
    role_name = models.CharField(max_length=100, unique=True)
    member = models.ForeignKey(Participant, on_delete=models.SET_NULL, null=True, blank=True, related_name='executive_roles')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ExecutiveBoard'
        ordering = ['id']

    def __str__(self):
        return f"{self.role_name} - {self.member.name if self.member else 'Vacant'}"


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    head = models.ForeignKey(Participant, on_delete=models.SET_NULL, null=True, blank=True, related_name='headed_departments')
    members = models.ManyToManyField(Participant, related_name='departments', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'Department'
        ordering = ['id']

    def __str__(self):
        return self.name