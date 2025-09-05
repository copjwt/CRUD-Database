from django.contrib import admin
from myapps.models import User,Developer,Class,Booking,Feedback,EntryPass,Admin,Report

# Register your models here.pytho
admin.site.register(User)
admin.site.register(Developer)
admin.site.register(Class)
admin.site.register(Booking)
admin.site.register(Feedback)
admin.site.register(EntryPass)
admin.site.register(Admin)
admin.site.register(Report)
