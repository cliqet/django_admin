from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group
from django.db import models
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)

from django_admin.constants import LIST_PAGE_COUNT
from django_admin.utils_models import get_model

# Add serializer class property to builtin Django models and 3rd party apps
# Handled in common.util_serializers.get_dynamic_serializer
LogEntry.admin_serializer = 'django_admin.serializers.AdminLogEntrySerializer'
Group.admin_serializer = 'django_admin.serializers.AdminGroupSerializer'
BlacklistedToken.admin_serializer = 'django_admin.serializers.AdminBlacklistedTokenSerializer'
OutstandingToken.admin_serializer = 'django_admin.serializers.AdminOutstandingTokenSerializer'


class BaseModelAdmin(admin.ModelAdmin):
    """
        Use this for all ModelAdmin classes.
        These are the supported model admin properties
    """
    def __init__(self, model, admin_site, *args, **kwargs):
        super().__init__(model, admin_site, *args, **kwargs)

        # This is the parent object of the current page which is used in change forms
        # This allows access for the BaseModelAdmin
        # to the current object in the change / detail view
        self.obj_instance = None

    list_per_page = LIST_PAGE_COUNT
    list_filter = []
    list_display = []
    list_display_links = []
    search_fields = []
    search_help_text = ''
    ordering = []
    fieldsets = ()
    autocomplete_fields = []
    custom_inlines = []

    # Extend these
    readonly_fields = ['created_at', 'updated_at']
    custom_actions = [{
        'func': 'delete',
        'label': 'Delete selected records'
    }]

    # A prefix custom route to use for the change link. A /<pk>/change will 
    # be appended. Do not put a trailing slash
    # Handle the custom route in the frontend
    custom_change_link = ''

    # Use for any dynamic component you want to render after custom inlines
    # Put strings which you will use as identifiers for UI to check
    extra_inlines = []

    # Data is autopopulated when list_filter is not empty
    # This is responsible for showing the labels and values needed for filtering 
    # based on list_filter fields
    table_filters = []

    # Name of component to render a custom table header
    table_header = ''

    # The get_model_admin_settings view sets this obj_instance if you need access to the 
    # instance of the current form
    def set_obj_instance(self, instance):
        self.obj_instance = instance

    # This is the source of inlines returned from getting a model admin settings data
    def get_custom_inlines(self):
        return self.custom_inlines
    
    # You can override this for dynamic generation of custom inlines
    def set_custom_inlines(self, custom_inlines = []):
        if custom_inlines:
            self.custom_inlines = custom_inlines


class CustomTabularInlineBase(type):
    def __new__(cls, name, bases, attrs):
        return super().__new__(cls, name, bases, attrs)
    

class CustomTabularInline(metaclass=CustomTabularInlineBase):
    def __init__(self, *args, **kwargs):
        for field_name, value in kwargs.items():
            setattr(self, field_name, value)


class BaseCustomInline(CustomTabularInline):
    """
        Base class to use for all custom inlines
    """
    # The app the model belongs to (all lowercase)
    app_label = ''
    # The model name (all lowercase)
    model_name = ''
    # A label (for the UI) to use for the model name
    model_name_label = ''
    # The fields to be displayed in the table
    list_display = ['pk']
    # The field which should be a link to the change form of the record.
    # Field should be present in list_display
    list_display_links = ['pk']
    list_per_page = LIST_PAGE_COUNT

    # A prefix custom route to use for the change link. A /<pk>/change will 
    # be appended. Do not put a trailing slash
    # Handle the custom route in the frontend
    custom_change_link = ''

    # Whether the inline table has a custom header component
    table_header = ''

    # Override this if you want a custom queryset
    # change_obj is the current record being changed in the detail page
    def get_queryset(self, change_obj):
        custom_inline_model = get_model(f'{self.app_label}.{self.model_name}')

        queryset = custom_inline_model.objects.all()

        for field in custom_inline_model._meta.get_fields():
            if isinstance(field, models.ForeignKey) and field.related_model == change_obj.__class__:
                fk_field = field
                break

        if fk_field:
            # Filter the queryset based on the ForeignKey relationship
            queryset = queryset.filter(**{fk_field.name: change_obj})

        return queryset

    


# Builtin Django models =================================================
class GroupAdmin(BaseModelAdmin):
    fieldsets = (
        ('Group Settings', {
            'fields': ('name', 'permissions'),
        }),
    )
    filter_horizontal = ['permissions']
    readonly_fields = []


class LogEntryAdmin(BaseModelAdmin):
    """
        Log Properties
        'action_time', 'user', 'content_type', 'object_repr', 'change_message', 'action_flag'
    """
    list_display = ('id', 'action_time', 'user', 'content_type', 'action_flag')
    list_filter = ['action_flag', 'content_type']
    list_per_page = 20
    search_fields = ['content_type__model', 'content_type__app_label']
    readonly_fields = ('object_id', 'action_time', 'user', 'content_type',
                       'object_repr', 'change_message', 'action_flag')
    
    fieldsets = (
        ('Fields', {
            'fields': (
                'id', 'action_time', 'user', 'content_type', 'object_repr', 'change_message', 
                'action_flag'
            ),
        }),
    )


# 3rd party models =================================================
class BlacklistedTokenAdmin(BaseModelAdmin):
    fieldsets = (
        ('BlacklistedToken Settings', {
            'fields': ('id', 'token',),
        }),
    )
    list_display = ['id', 'token']
    list_display_links = ['token']
    autocomplete_fields = ['token']
    readonly_fields = []


class OutstandingTokenAdmin(BaseModelAdmin):
    fieldsets = (
        ('OutstandingToken Settings', {
            'fields': ('jti', 'user'),
        }),
    )
    list_display = ['id', 'jti', 'user']
    list_display_links = ['jti']
    search_fields = ['jti', 'user']
    search_help_text = 'Search by jti or user'
    readonly_fields = []
# ===============================================================



admin.site.unregister(Group)
admin.site.register(Group, GroupAdmin)
admin.site.unregister(BlacklistedToken)
admin.site.register(BlacklistedToken, BlacklistedTokenAdmin)
admin.site.unregister(OutstandingToken)
admin.site.register(OutstandingToken, OutstandingTokenAdmin)
admin.site.register(LogEntry, LogEntryAdmin)


