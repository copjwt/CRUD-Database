from django.db import models
from django.core.validators import MinLengthValidator, RegexValidator,MinValueValidator, MaxValueValidator
import qrcode
import uuid
from io import BytesIO
from django.core.files import File
from PIL import Image, ImageDraw
from datetime import date, datetime
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password

class User(models.Model):
    userID = models.AutoField(primary_key=True)
    user_first_name = models.CharField(max_length=50)
    user_last_name = models.CharField(max_length=50)
    user_email = models.EmailField(unique=True)
    user_QR = models.ImageField(upload_to='user_QR', blank=True , null=True)
    user_password = models.CharField(max_length=128)
    user_telephone = models.CharField(
        max_length=10,
        validators=[MinLengthValidator(10), RegexValidator(r'^\d+$', 'Only digits are allowed')])
    is_admin = models.BooleanField(default=False)
    user_DOB = models.DateField()
    last_login = models.DateTimeField(null=True, blank=True)

    def set_password(self, raw_password):
        self.user_password = make_password(raw_password)
    
    def check_password(self, raw_password):
        return check_password(raw_password, self.user_password)

    def __str__(self):
        return f"User ID : {self.userID} Name : {self.user_first_name} {self.user_last_name}"
    
    def save(self, *args, **kwargs):
        qrcode_img = qrcode.make(self.user_QR)
        qrcode_img = qrcode_img.convert('RGB')

        canvas_size = (290, 290)
        canvas = Image.new('RGB', canvas_size, 'white')

        qr_width, qr_height = qrcode_img.size
        offset = ((canvas_size[0] - qr_width) // 2, (canvas_size[1] - qr_height) // 2)

        canvas.paste(qrcode_img, offset)

        buffer = BytesIO()
        canvas.save(buffer, format='PNG')
        buffer.seek(0)
        fname = f'qr_code-{self.userID}.png'
        self.user_QR.save(fname, File(buffer), save=False)
        canvas.close()
        buffer.close()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):

        # Fetch all bookings related to this user
        bookings = Booking.objects.filter(userID=self)

        # Decrement the registered participants for each class in the bookings
        for booking in bookings:
            class_instance = booking.classID
            if class_instance.class_registered_participant > 0:
                class_instance.class_registered_participant -= 1
                class_instance.save()

        # Delete the bookings
        bookings.delete()

        # Call the default delete method to delete the User instance
        super().delete(*args, **kwargs)

    
class Feedback(models.Model):
    feedbackID = models.AutoField(primary_key=True)
    userID = models.ForeignKey(User, on_delete=models.CASCADE, related_name="feedbacks")
    type = models.CharField(max_length=128, default="servicefeedback")
    feedback_status = models.CharField(
        max_length=20,
        choices=[('Pending', 'Pending'), ('Resolved', 'Resolved'), ('Rejected', 'Rejected')],
        default='Pending'
    )   
    comment = models.TextField()
    date_submitted = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Feedback {self.feedback_status} from {self.userID}"


class Class(models.Model):
    classID = models.AutoField(primary_key=True)
    class_name = models.CharField(max_length=50)
    class_date = models.DateField()
    class_time_start = models.TimeField(default="00:00")
    class_time_end = models.TimeField(default="00:00")
    class_QR = models.ImageField(upload_to='class_QR', blank=True)
    class_max_participant = models.IntegerField()
    class_registered_participant = models.IntegerField()

    def __str__(self):
        return f"ID :{self.classID} | Class : {self.class_name}"
    
    def save(self, *args, **kwargs):
        qrcode_img = qrcode.make(self.class_QR)
        qrcode_img = qrcode_img.convert('RGB')

        canvas_size = (290, 290)
        canvas = Image.new('RGB', canvas_size, 'white')

        qr_width, qr_height = qrcode_img.size
        offset = ((canvas_size[0] - qr_width) // 2, (canvas_size[1] - qr_height) // 2)

        canvas.paste(qrcode_img, offset)

        buffer = BytesIO()
        canvas.save(buffer, format='PNG')
        buffer.seek(0)
        fname = f'qr_code-{self.classID}.png'
        self.class_QR.save(fname, File(buffer), save=False)
        canvas.close()
        buffer.close()
        super().save(*args, **kwargs)


class Booking(models.Model):
    bookID = models.AutoField(primary_key=True)
    userID = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    classID = models.ForeignKey(Class, on_delete=models.CASCADE, related_name="bookings")
    book_date = models.DateField()

    def __str__(self):
        return f"Booking {self.bookID}"


class EntryPass(models.Model):
    entrypassID = models.AutoField(primary_key=True)
    entrypass_QR = models.ImageField(upload_to='entrypass_QR', blank=True)
    entrypass_date_start = models.DateField(null=True, blank=True)
    entrypass_date_end = models.DateField(null=True, blank=True)
    entrypass_status = models.CharField(
        max_length=50,
        choices=[
            ('Non-Subscribed', 'Non-Subscribed'),
            ('Subscribed', 'Subscribed'),
        ],
        default='Non-Subscribed' 
    )

    def __str__(self):
        return f"EntryPass {self.entrypassID}"
        
    

class Developer(models.Model):
    developerID = models.AutoField(primary_key=True)
    developer_email = models.EmailField(unique=True)
    developer_password = models.CharField(max_length=128)

    def __str__(self):
        return f"Developer {self.developerID}"
    
class Payment(models.Model):
    paymentID = models.AutoField(primary_key=True)
    userID = models.ForeignKey(User, on_delete=models.CASCADE, related_name="payments")
    payment_name_on_card = models.CharField(max_length=50)
    payment_credit_card_number = models.CharField(max_length=16, validators=[MinLengthValidator(16)])
    payment_exp_month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        help_text="Enter the expiration month (1-12)."
    )
    payment_exp_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(datetime.now().year)],
        help_text="Enter the 4-digit expiration year."
    )
    payment_cvv = models.CharField(max_length=4, validators=[MinLengthValidator(3)])
    payment_resubscribe = models.BooleanField()

    # method checks if the card’s expiration date has passed
    def is_valid_expiration_date(self):
        today = date.today()
        return (self.payment_exp_year > today.year) or (
            self.payment_exp_year == today.year and self.payment_exp_month >= today.month
        )

    def __str__(self):
        return f"Payment ID : {self.paymentID} of user {self.userID}"
    
class Admin(models.Model):
    adminID = models.AutoField(primary_key=True)
    admin_first_name = models.CharField(max_length=50)
    admin_email = models.EmailField(unique=True)
    admin_password = models.CharField(max_length=128)
    is_admin = models.BooleanField(default=True)

    def set_password(self, raw_password):
        self.admin_password = make_password(raw_password)
    
    def check_password(self, raw_password):
        return check_password(raw_password, self.admin_password)

    def __str__(self):
        return f"User ID : {self.adminID} Name : {self.admin_first_name}"
    
class Report(models.Model):
    reportID = models.AutoField(primary_key=True)
    adminID = models.ForeignKey(Admin, on_delete=models.CASCADE, related_name="reports")
    report_type = models.CharField(max_length=128, default="servicefeedback")
    report_status = models.CharField(
        max_length=20,
        choices=[('Pending', 'Pending'), ('Received', 'Received')],
        default='Pending'
    )
    comment = models.TextField(null=True, blank=True)
    reply = models.TextField(null=True, blank=True)
    date_submitted = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Report {self.report_status} from Admin {self.adminID.admin_first_name}"