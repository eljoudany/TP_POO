from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import (
    CustomUser, Direction, Division, Agent,
    Message, MessageStatus, MessageHistory
)
from .serializers import (
    CustomUserSerializer, DirectionSerializer, DivisionSerializer,
    AgentSerializer, MessageSerializer, MessageStatusSerializer,
    MessageHistorySerializer
)


class CustomUserViewSet(viewsets.ModelViewSet):
    """ViewSet for CustomUser management."""
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Users can only see their own data unless they're admin
        if user.role != 'bureau':
            return CustomUser.objects.filter(pk=user.pk)
        return CustomUser.objects.all()


class DirectionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Direction management."""
    queryset = Direction.objects.all()
    serializer_class = DirectionSerializer
    permission_classes = [IsAuthenticated]


class DivisionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Division management."""
    queryset = Division.objects.all()
    serializer_class = DivisionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Users can only see divisions in their department
        if user.department and user.department != 'direction':
            return Division.objects.filter(direction__code=user.department)
        return Division.objects.all()


class AgentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Agent management."""
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Users can only see agents in their division
        if user.department and user.department != 'direction':
            return Agent.objects.filter(division__direction__code=user.department)
        return Agent.objects.all()


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet for Message management."""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Filter based on user role
        if user.role == 'bureau':
            # Bureau sees all messages
            return Message.objects.all()
        elif user.role == 'direction':
            # Direction sees messages sent to their direction
            return Message.objects.filter(direction_envoyee__code=user.department)
        elif user.role == 'division':
            # Division sees messages sent to their division
            return Message.objects.filter(division_envoyee__direction__code=user.department)
        elif user.role == 'agent':
            # Agent sees messages sent to them
            return Message.objects.filter(agent_envoyee__name__icontains=user.name)
        return Message.objects.none()

    def perform_create(self, serializer):
        """Set the sender and initial status when creating a message."""
        serializer.save(
            expediteur=self.request.user,
            statut_actuel='non_lu'
        )

    @action(detail=True, methods=['post'])
    def mark_received(self, request, pk=None):
        """Mark message as received by the user."""
        message = self.get_object()
        user = request.user
        message.mark_as_received(user)
        return Response({'status': 'message marked as received'})

    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        """Soft delete message for specific user."""
        message = self.get_object()
        message.soft_delete(request.user)
        return Response({'status': 'message soft deleted'})


class MessageStatusViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for MessageStatus management."""
    queryset = MessageStatus.objects.all()
    serializer_class = MessageStatusSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return MessageStatus.objects.filter(user=user)


class MessageHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for MessageHistory management."""
    queryset = MessageHistory.objects.all()
    serializer_class = MessageHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Bureau sees all history, others see their own
        if user.role == 'bureau':
            return MessageHistory.objects.all()
        return MessageHistory.objects.filter(
            models.Q(from_user=user) | models.Q(to_user=user)
        )