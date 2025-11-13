from django.db import models

class Contact(models.Model):
    SUBJECT_CHOICES = [
        ('hostel', 'Hostel'),
        ('academics', 'Academics'),
        ('facilities', 'Facilities'),
        ('ranging', 'Ranging'),
        ('others', 'Others'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"


from account.models import Account

class Complaint(models.Model):
    CATEGORY_CHOICES = [
        ('hostel', 'Hostel'),
        ('academics', 'Academics'),
        ('facilities', 'Facilities'),
        ('ragging', 'Ragging'),
        ('others', 'Others'),
    ]

    student = models.ForeignKey(Account, on_delete=models.CASCADE, null=True, blank=True)

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    details = models.TextField()
    document = models.FileField(upload_to="complaints/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('resolved', 'Resolved')],
        default='pending'
    )

    def __str__(self):
        #  handle anonymous student and show readable category
        student_name = getattr(self.student, 'name', 'Anonymous')
        return f"{self.get_category_display()} complaint by {student_name}"
