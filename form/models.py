from django.db import models

class StudentInfo(models.Model):   # You can rename this to Student if you want
    # Allow multiple registrations for the same email (no unique constraint)
    email = models.EmailField()
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    date_time = models.DateTimeField()
    address = models.CharField(max_length=255)
    referral = models.CharField(max_length=100)
    course_registered = models.CharField(max_length=100)  # NEW FIELD

    def __str__(self):
        return f"{self.first_name} {self.last_name} {self.date_time}"

COURSE_CHOICES = [
    ('Cybersecurity', 'Cybersecurity'),
    ('Web Development', 'Web Development'),
    ('Data Analysis', 'Data Analysis'),
    ('Cloud Computing', 'Cloud Computing'),
    ('Virtual Assistant', 'Virtual Assistant'),
]