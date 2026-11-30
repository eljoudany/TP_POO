from rest_framework import serializers
from .models import (
    CustomUser, Direction, Division, Agent,
    Message, MessageStatus, MessageHistory
)


class CustomUserSerializer(serializers.ModelSerializer):
    """Serializer for CustomUser model."""
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email',
            'role', 'department', 'is_active_session', 'date_joined'
        ]
        read_only_fields = ['date_joined']


class DirectionSerializer(serializers.ModelSerializer):
    """Serializer for Direction model."""
    class Meta:
        model = Direction
        fields = ['id', 'name', 'code']


class DivisionSerializer(serializers.ModelSerializer):
    """Serializer for Division model."""
    class Meta:
        model = Division
        fields = ['id', 'name', 'code', 'direction']


class AgentSerializer(serializers.ModelSerializer):
    """Serializer for Agent model."""
    class Meta:
        model = Agent
        fields = ['id', 'name', 'division', 'email', 'phone']


class MessageStatusSerializer(serializers.ModelSerializer):
    """Serializer for MessageStatus model."""
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = MessageStatus
        fields = [
            'id', 'message', 'status', 'viewed_at',
            'user', 'user_name', 'created_at'
        ]
        read_only_fields = ['created_at', 'viewed_at', 'user']


class MessageHistorySerializer(serializers.ModelSerializer):
    """Serializer for MessageHistory model."""
    from_user_name = serializers.CharField(source='from_user.username', read_only=True)
    to_user_name = serializers.CharField(source='to_user.username', read_only=True)

    class Meta:
        model = MessageHistory
        fields = [
            'id', 'message', 'from_user', 'to_user',
            'action', 'description', 'timestamp',
            'from_user_name', 'to_user_name'
        ]
        read_only_fields = ['timestamp']


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model with nested data."""
    expediteur_name = serializers.CharField(source='expediteur.username', read_only=True)
    destinataire_prevue_name = serializers.CharField(
        source='destinataire_prevue.username', read_only=True
    )
    direction_envoyee_name = serializers.CharField(
        source='direction_envoyee.name', read_only=True
    )
    division_envoyee_name = serializers.CharField(
        source='division_envoyee.name', read_only=True
    )
    agent_envoyee_name = serializers.CharField(
        source='agent_envoyee.name', read_only=True
    )
    est_supprime_display = serializers.BooleanField(read_only=True)

    class Meta:
        model = Message
        fields = [
            'id', 'titre', 'contenu', 'priorite', 'date_creation',
            'expediteur', 'expediteur_name',
            'destinataire_prevue', 'destinataire_prevue_name',
            'direction_envoyee', 'direction_envoyee_name',
            'division_envoyee', 'division_envoyee_name',
            'agent_envoyee', 'agent_envoyee_name',
            'fichier_attaché', 'statut_actuel',
            'est_supprime', 'est_supprime_display'
        ]
        read_only_fields = ['date_creation']