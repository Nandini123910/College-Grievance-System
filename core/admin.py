# from django.contrib import admin
# from core.models import Contact


# @admin.register(Contact)
# class ContactAdmin(admin.ModelAdmin):
#     list_display = ('name', 'email', 'subject', 'created_at')  # columns in list view
#     list_filter = ('subject', 'created_at')  # filters on the right side
#     search_fields = ('name', 'email', 'message')  # search bar fields
#     ordering = ('-created_at',)  # newest first
from django.contrib import admin
from .models import Contact

SUBJECT_GROUP_MAP = {
    "HostelStaff": "hostel",
    "AcademicsStaff": "academics",
    "FacilitiesStaff": "facilities",
    "RangingStaff": "ranging",
    "OthersStaff": "others",
}


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("masked_name", "subject", "message", "created_at")
    list_filter = ("subject", "created_at")
    search_fields = ("name", "message")
    ordering = ("-created_at",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs  # superadmin sees all
        for group, subject in SUBJECT_GROUP_MAP.items():
            if request.user.groups.filter(name=group).exists():
                return qs.filter(subject=subject)  # staff see only their subject
        return qs.none()

    def masked_name(self, obj):
        """Mask student names for staff, show full for superadmin"""
        request = getattr(self, "request", None)
        if request and request.user.is_superuser:
            return obj.name
        return obj.name[0] + "*" * (len(obj.name) - 2) + obj.name[-1] if len(obj.name) > 2 else "****"

    masked_name.short_description = "Name"

    def get_list_display(self, request):
        """Attach request to use inside masked_name"""
        self.request = request
        return super().get_list_display(request)


# complaints/admin.py
from django.contrib import admin
from .models import Complaint

SUBJECT_GROUP_MAP = {
    "HostelStaff": "hostel",
    "AcademicsStaff": "academics",
    "FacilitiesStaff": "facilities",
    "RaggingStaff": "ragging",
    "OthersStaff": "others",
}

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("masked_name", "category", "details", "status", "created_at")
    list_filter = ("category", "status", "created_at")
    search_fields = ("student__name", "details")
    ordering = ("-created_at",)
    actions = ["mark_as_pending", "mark_as_in_progress", "mark_as_resolved"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        for group, subject in SUBJECT_GROUP_MAP.items():
            if request.user.groups.filter(name=group).exists():
                return qs.filter(category=subject)
        return qs.none()

    def masked_name(self, obj):
        request = getattr(self, "request", None)
        if request and request.user.is_superuser:
            return obj.student.name
        return obj.student.name[0] + "*" * (len(obj.student.name) - 2) + obj.student.name[-1] if len(obj.student.name) > 2 else "****"

    masked_name.short_description = "Student"

    def get_list_display(self, request):
        self.request = request
        return super().get_list_display(request)
    
     # --- Admin actions to update status ---
    def mark_as_pending(self, request, queryset):
        updated = queryset.update(status="Pending")
        self.message_user(request, f"{updated} complaint(s) marked as Pending.")
    mark_as_pending.short_description = "Mark selected complaints as Pending"

    def mark_as_in_progress(self, request, queryset):
        updated = queryset.update(status="In Progress")
        self.message_user(request, f"{updated} complaint(s) marked as In Progress.")
    mark_as_in_progress.short_description = "Mark selected complaints as In Progress"

    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(status="Resolved")
        self.message_user(request, f"{updated} complaint(s) marked as Resolved.")
    mark_as_resolved.short_description = "Mark selected complaints as Resolved"

