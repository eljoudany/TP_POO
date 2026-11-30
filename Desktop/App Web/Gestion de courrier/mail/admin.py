from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Direction, Division, Agent, Message, MessageStatus, MessageHistory


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin configuration for CustomUser."""
    model = CustomUser
    list_display = ['username', 'role', 'department', 'is_staff']
    list_filter = ['role', 'department']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['username']

    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role', 'department', 'is_active_session')}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('role', 'department')}),
    )


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'direction']
    list_filter = ['direction']
    search_fields = ['name', 'code', 'direction__name']


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['name', 'division']
    list_filter = ['division']
    search_fields = ['name', 'division__name', 'division__direction__name']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['titre', 'expediteur', 'destinataire_prevue', 'statut_actuel', 'date_creation']
    list_filter = ['statut_actuel', 'direction_envoyee', 'division_envoyee']
    search_fields = ['titre', 'contenu']
    date_hierarchy = 'date_creation'


@admin.register(MessageStatus)
class MessageStatusAdmin(admin.ModelAdmin):
    list_display = ['message', 'user', 'status', 'viewed_at']
    list_filter = ['status']
    search_fields = ['message__titre', 'user__username']


@admin.register(MessageHistory)
class MessageHistoryAdmin(admin.ModelAdmin):
    list_display = ['message', 'from_user', 'to_user', 'action', 'timestamp']
    search_fields = ['message__titre', 'from_user__username', 'to_user__username']