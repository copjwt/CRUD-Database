from django.urls import path
from myapps import views


urlpatterns = [
    # User-related URLs
    path("", views.first_page, name="first_page"),  # Default Home page
    path('login/', views.user_login, name='login'),  # User login page
    path('register/', views.user_signup, name='register'),  # User registration page
    path("signup/", views.register, name="signup"),  # Alternate User signup page
    path("classbooking/<int:userID>/", views.class_booking, name="class_booking"),  # View and book available classes
    path("book_class/<int:userID>/<int:classID>/", views.book_class, name="book_class"),  # Book a specific class
    path("entrypass/<int:userID>/", views.entry_pass, name="entry_pass"),  # Entry pass management
    path("myclass/<int:userID>/", views.my_class, name="my_class"),  # User's booked classes
    path("feedback/<int:userID>/", views.feedback, name="feedback"),  # Submit feedback
    path("payment/<int:userID>/", views.payment, name="payment"),  # Manage payments
    path("personalinformation/<int:userID>/", views.personal_information, name="personal_information"),  # User personal information
    path("test/", views.test, name="test"),  # Test page
    path('main/<int:userID>/', views.main, name='main'),  # Main dashboard for users

    # Admin-related URLs
    path("adminlogin/<int:adminID>", views.log_in_admin, name="admin_login"),  # Admin login page
    path("mainadmin/<int:adminID>", views.main_admin, name="main_admin"),  # Main dashboard for admins
    path("adminfeedback/<int:adminID>/", views.admin_feedback, name="admin_feedback"),  # Manage feedback
    path('adminfeeback/<int:adminID>/edit/<int:feedback_id>', views.admin_feedback_edit, name='admin_feedback_edit'),   # Edit feedback

    # Admin class management
    path("adminclass/<int:adminID>/", views.admin_class, name="admin_class"),  # Admin view for classes
    path('admin_class_add/<int:adminID>', views.admin_class_add, name='admin_class_add'),  # Add a new class
    path('adminclass/<int:adminID>/edit/<int:class_id>', views.admin_class_edit, name='admin_class_edit'),
    path('adminclass/<int:adminID>/delete/<int:class_id>', views.admin_class_delete, name='admin_class_delete'),

    # Admin user management
    path("adminuser/<int:adminID>/", views.admin_user, name="admin_user"),  # Admin view for user management
    path('adminuser/<int:adminID>/edit/<int:user_id>', views.admin_user_edit, name='admin_user_edit'),
    path('adminuser/<int:adminID>/delete/<int:user_id>', views.admin_user_delete, name='admin_user_delete'),

    # Admin reports
    path("adminreport/<int:adminID>/", views.admin_report, name="admin_report"),  # Admin report management
    path("report/<int:adminID>/", views.report, name="report"),  # Submit a report

    path('email_confirm/', views.changepassword, name='email_confirm'),
    path('resetpassword/<int:user_id>/', views.reset_password, name='reset_password'),

    # test
    path("test1" , views.test1),
]
