from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.http import  HttpResponse
from django.contrib import messages
from django.contrib.auth import login
from myapps.models import User
from myapps.models import *
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password
from datetime import date, timedelta
from django.utils.timezone import now

def first_page(request):
    return render(request,"first_page.html")

def main(request, userID):
    try:
        user = User.objects.get(userID=userID)
    except User.DoesNotExist:
        return render(request, 'log_in.html')
    
    entrypass = EntryPass.objects.filter(entrypassID=userID).first()
    return render(request, 'main.html', {'user': user,"entrypass": entrypass})

def user_login(request):

    if request.method == 'POST':
        email = request.POST.get('username')
        password = request.POST.get('password')

        # Try fetching the user from the User table
        try:
            user = User.objects.get(user_email=email)
            if user.check_password(password):
                return redirect('main', userID=user.userID)
        except User.DoesNotExist:
            pass

        # Try fetching the admin from the Admin table
        try:
            admin = Admin.objects.get(admin_email=email)
            if password == admin.admin_password:
                return redirect('main_admin', adminID=admin.adminID)
        except Admin.DoesNotExist:
            pass

        messages.error(request, "Invalid email or password.")
        return render(request, 'log_in.html')

    return render(request, 'log_in.html')

def user_signup(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        birth_date = request.POST.get('birth_date')
        terms = request.POST.get('terms')

        if not terms:
            messages.error(request, "You must agree to the Terms & Service to register.")
            return render(request, 'register.html')

        if User.objects.filter(user_email=email).exists():
            messages.error(request, "Email is already registered.")
            return render(request, 'register.html')
        if Admin.objects.filter(admin_email=email).exists():
            messages.error(request, "Email is already registered.")
            return render(request, 'register.html')
        try:
            hashed_password = make_password(password)

            new_user = User.objects.create(
                user_email=email,
                user_password=hashed_password,  
                user_first_name=first_name,
                user_last_name=last_name,
                user_telephone=phone,
                user_DOB=birth_date,
            )
            
            new_user.save()

            messages.success(request, "Registration successful! You can now log in.")
            return redirect('login')  
        except ValidationError as e:
            messages.error(request, f"Error: {e.message}")
            return render(request, 'register.html')

    return render(request, 'register.html')

def register(request):
    return render(request,"register.html")


def class_booking(request, userID):

    user = User.objects.get(userID=userID)
    
    selected_date = request.GET.get("date", date.today().isoformat())
    
    # Ensure the selected date is not in the past
    if selected_date < date.today().isoformat():
        selected_date = date.today().isoformat()

    # Fetch classes for the selected date
    today_classes = Class.objects.filter(class_date=selected_date)

    return render(request, "class_booking.html", {
        "user": user,
        "today_classes": today_classes,
        "selected_date": selected_date,
    })

def book_class(request, userID, classID):
    user = User.objects.get(userID=userID)
    selected_class = Class.objects.get(classID=classID)

    # Check if the class date is in the past
    if selected_class.class_date < now().date():
        messages.error(request, "You cannot book a class in the past!")
        return redirect('class_booking', userID=userID)

    # Check if the user has already booked this class
    if Booking.objects.filter(userID=user, classID=selected_class).exists():
        messages.error(request, f"You have already booked the {selected_class.class_name} class!")
        return redirect('class_booking', userID=userID)

    # Check if the class is not full
    if selected_class.class_registered_participant < selected_class.class_max_participant:
        # Register the user in the class
        selected_class.class_registered_participant += 1
        selected_class.save()

        # Create a booking record
        Booking.objects.create(userID=user, classID=selected_class, book_date=selected_class.class_date)
        messages.success(request, f"You have successfully booked the {selected_class.class_name} class!")
    else:
        messages.error(request, f"The {selected_class.class_name} class is already full!")


    return redirect('class_booking', userID=userID)


def entry_pass(request, userID):
    user = get_object_or_404(User, userID=userID)
    context = {
        'user': user,
        'userID': userID,
        'user_QR': user.user_QR, 
    }
    return render(request, 'entry_pass.html', context)

def my_class(request, userID):
    user = User.objects.get(userID=userID)
    
    # Fetch only upcoming or ongoing classes booked by the user
    booked_classes = Booking.objects.filter(
        userID=user,
        classID__class_date__gte=now().date()  # Filter classes with date >= today
    ).order_by('classID__class_date')  # Order by date

    return render(request, "my_class.html", {
        "user": user,
        "booked_classes": booked_classes,
    })

def feedback(request, userID):
    try:
        user = User.objects.get(userID=userID)
        if request.method == 'POST':
            type = request.POST.get('type')
            subject = request.POST.get('subject')

            new_feedback = Feedback.objects.create(
                userID= user,
                type=type,
                comment=subject,
            )
            new_feedback.save()
            return redirect('main', userID=user.userID)
        else:
            return render(request, "feedback.html", {'user': user})
    except User.DoesNotExist:
        return render(request, 'log_in.html')

def payment(request, userID):
    user = User.objects.get(userID=userID)
    # Get the user's entry pass or create a new one if it doesn't exist
    entrypass = EntryPass.objects.filter(entrypassID=userID).first()

    if request.method == 'POST':
        # Check the status of the EntryPass
        if entrypass:
            if entrypass.entrypass_status == "Non-Subscribed":
                # Update to subscribed and set start and end dates
                entrypass.entrypass_status = "Subscribed"
                entrypass.entrypass_date_start = date.today()
                entrypass.entrypass_date_end = date.today() + timedelta(days=30)
            elif entrypass.entrypass_status == "Subscribed":
                # Extend the end date by one month
                entrypass.entrypass_date_end += timedelta(days=30)
        else:
            # Create a new EntryPass if it doesn't exist
            entrypass = EntryPass.objects.create(
                entrypassID=userID,
                entrypass_status="Subscribed",
                entrypass_date_start=date.today(),
                entrypass_date_end=date.today() + timedelta(days=30),
            )

        # Save the changes to the EntryPass
        entrypass.save()

        # Redirect back to the main page
        return redirect('main', userID=user.userID)

    return render(request, "payment.html", {"user": user, "entrypass": entrypass})

def personal_information(request,userID):
    
    user = User.objects.get(userID=userID)
    entrypass = EntryPass.objects.filter(entrypassID=userID).first()

    if entrypass and entrypass.entrypass_date_start and entrypass.entrypass_date_end:
        subscription_period = (entrypass.entrypass_date_end - entrypass.entrypass_date_start).days
    else:
        subscription_period = None

    return render(request, "personal_information.html", {
        "user": user,
        "entrypass": entrypass,
        "subscription_period": subscription_period,
    })

def test(request): 
    all_user = User.objects.all()
    return render(request,"test.html",{"all_user":all_user})

def log_in_admin(request):
    return render(request,"log_in_admin.html")

def main_admin(request, adminID):
    admin = Admin.objects.get(adminID = adminID)
    return render(request, 'main_admin.html',{"admin": admin})




def admin_class(request, adminID):
    admin = Admin.objects.get(adminID=adminID)
    all_class = Class.objects.all()
    return render(request, "admin_class.html", {"all_class": all_class, "admin": admin})

def admin_feedback(request, adminID):
    admin = Admin.objects.get(adminID=adminID)
    all_feedback = Feedback.objects.all()
    return render(request, "admin_feedback.html", {"all_feedback": all_feedback, "admin": admin})

def admin_user(request, adminID):
    admin = Admin.objects.get(adminID=adminID)
    
    # Fetch all users
    all_users = User.objects.all()

    # Fetch associated entry passes for each user
    users_with_entrypasses = [
        (user, EntryPass.objects.filter(entrypassID=user.userID).first()) for user in all_users
    ]

    return render(request, "admin_user.html", {
        "admin": admin,
        "users_with_entrypasses": users_with_entrypasses,
    })

def admin_user_edit(request, adminID, user_id):

    admin = Admin.objects.get(adminID=adminID)  # Retrieve admin object
    user = get_object_or_404(User, userID=user_id)  # Retrieve user object

    if request.method == 'POST':
        # Update user details
        user.user_first_name = request.POST.get('first_name')
        user.user_last_name = request.POST.get('last_name')
        user.user_email = request.POST.get('email')
        user.save()  # Save changes

        return redirect('admin_user', adminID=adminID)  # Redirect with adminID

    return render(request, 'admin_user_edit.html', {'user': user, 'admin': admin})


def admin_user_delete(request, adminID, user_id):

    admin = Admin.objects.get(adminID=adminID)  # Retrieve admin object
    user = get_object_or_404(User, userID=user_id)  # Retrieve user object

    user.delete()  # Delete the user
    return redirect('admin_user', adminID=adminID)  # Redirect with adminID

def admin_class_add(request, adminID):

    admin = Admin.objects.get(adminID=adminID)  # Get the admin object

    if request.method == 'POST':
        # Retrieve form data
        class_name = request.POST.get('class_name')
        class_date = request.POST.get('class_date')
        class_time_start = request.POST.get('class_time_start')
        class_time_end = request.POST.get('class_time_end')
        class_max_participant = request.POST.get('class_max_participant')

        # Create and save the new class
        new_class = Class(
            class_name=class_name,
            class_date=class_date,
            class_time_start=class_time_start,
            class_time_end=class_time_end,
            class_max_participant=class_max_participant,
            class_registered_participant=0
        )
        new_class.save()

        # Redirect back to the admin class management page with adminID
        return redirect('admin_class', adminID=adminID)

    # Render the class addition form
    return render(request, 'admin_class_add.html', {'admin': admin})

def admin_class_edit(request, adminID, class_id):

    admin = Admin.objects.get(adminID=adminID)  # Retrieve admin object
    edit_class = get_object_or_404(Class, classID=class_id)  # Retrieve class object

    if request.method == 'POST':
        # Update class fields
        edit_class.class_name = request.POST.get('name')
        edit_class.class_date = request.POST.get('date')
        edit_class.class_time_start = request.POST.get('start')
        edit_class.class_time_end = request.POST.get('end')
        edit_class.class_max_participant = request.POST.get('max')

        edit_class.save()  # Save changes
        return redirect('admin_class', adminID=adminID)  # Redirect with adminID

    return render(request, 'admin_class_edit.html', {'class': edit_class, 'admin': admin})

def admin_class_delete(request, adminID, class_id):

    admin = Admin.objects.get(adminID=adminID)  # Retrieve admin object
    class_instance = get_object_or_404(Class, classID=class_id)  # Retrieve class object

    class_instance.delete()  # Delete the class
    return redirect('admin_class', adminID=adminID)  # Redirect with adminID

def admin_feedback_edit(request, adminID, feedback_id):

    admin = Admin.objects.get(adminID=adminID)  # Retrieve admin object
    feedback = get_object_or_404(Feedback, feedbackID=feedback_id)  # Retrieve feedback object

    if request.method == 'POST':
        # Update feedback status
        feedback.feedback_status = request.POST.get('status', feedback.feedback_status)
        feedback.save()  # Save changes

        return redirect('admin_feedback', adminID=adminID)  # Redirect with adminID

    return render(request, 'admin_feedback_edit.html', {'feedback': feedback, 'admin': admin})

def admin_report(request,adminID):
    all_reports = Report.objects.all()
    admin = Admin.objects.get(adminID=adminID)
    return render(request, "admin_report.html", {"all_reports": all_reports,'admin': admin})


def report(request, adminID):

    try:
        admin = Admin.objects.get(adminID=adminID)  # Ensure admin exists
    except Admin.DoesNotExist:
        return redirect('login')  # Redirect if the admin is invalid

    if request.method == 'POST':
        # Get data from the form
        report_type = request.POST.get('type')
        comment = request.POST.get('comment')

        # Create a new report
        new_report = Report.objects.create(
            adminID=admin,  # Link the report to the admin
            report_type=report_type,
            comment=comment
        )
        new_report.save()  # Save the new report

        return redirect('admin_report',adminID=admin.adminID)  # Redirect to the admin dashboard after submission

    return render(request, 'report.html', {'admin': admin})  # Render the report submission form

def changepassword(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(user_email=email)
            return redirect(reverse('reset_password', args=[user.userID]))
        except User.DoesNotExist:
            messages.error(request, "Email not found. Please try again.")
            return render(request, 'email_confirm.html')

    return render(request, 'email_confirm.html') 


def reset_password(request, user_id):
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'resetpassword.html')

        try:
            user = User.objects.get(userID=user_id)
            user.user_password = make_password(new_password)
            user.save()
            messages.success(request, "Password changed successfully!")
            return redirect('login')
        except User.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('confirm_email')

    return render(request, 'resetpassword.html')  

def test1(request):
    return render(request, "test1.html")

