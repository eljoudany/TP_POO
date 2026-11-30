from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.utils import timezone


class CustomUser(AbstractUser):
    """Custom user model with role-based access control."""

    ROLE_CHOICES = [
        ('bureau', 'Bureau d\'Ordre'),
        ('direction', 'Direction'),
        ('division', 'Division'),
        ('agent', 'Agent'),
    ]

    DEPARTMENT_CHOICES = [
        ('direction', 'Direction'),
        ('drhas', 'DRHAS'),
        ('degov', 'DEGOV'),
        ('daafl', 'DAAFL'),
        ('grh', 'GRH'),
        ('as', 'AS'),
        ('justice', 'JUSTICE'),
        ('sante', 'SANTÉ'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='bureau')
    department = models.CharField(max_length=20, choices=DEPARTMENT_CHOICES, blank=True)
    is_active_session = models.BooleanField(default=True)

    # Fix related_name clashes with auth
    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        related_name='mail_customuser_groups',
        related_query_name='mail_customuser',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        related_name='mail_customuser_permissions',
        related_query_name='mail_customuser',
    )

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


STATUS_CHOICES = [
    ('non_lu', 'Non lu (Unread)'),
    ('recu', 'Reçu (Received)'),
]


class Direction(models.Model):
    """Direction levels (DRHAS, DEGOV, DAAFL)."""

    name = models.CharField(max_length=20, unique=True)
    code = models.CharField(max_length=10, unique=True)

    class Meta:
        verbose_name = 'Direction'
        verbose_name_plural = 'Directions'

    def __str__(self):
        return self.name


class Division(models.Model):
    """Divisions within each direction (GRH, AS, JUSTICE, SANTÉ)."""

    name = models.CharField(max_length=20, unique=True)
    code = models.CharField(max_length=10, unique=True)
    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, related_name='divisions')

    class Meta:
        verbose_name = 'Division'
        verbose_name_plural = 'Divisions'
        unique_together = ['name', 'direction']

    def __str__(self):
        return f"{self.name} ({self.direction.name})"


class Agent(models.Model):
    """Agents within each division."""

    name = models.CharField(max_length=100)
    division = models.ForeignKey(Division, on_delete=models.CASCADE, related_name='agents')
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = 'Agent'
        verbose_name_plural = 'Agents'

    def __str__(self):
        return f"{self.name} ({self.division.name})"


class MessageStatus(models.Model):
    """Tracking message status through the system."""

    message = models.ForeignKey('Message', on_delete=models.CASCADE, related_name='statuses')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='non_lu')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='message_statuses')
    viewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Statut de message'
        verbose_name_plural = 'Statuts de message'
        unique_together = ['message', 'user']

    def __str__(self):
        return f"{self.message.titre} - {self.get_status_display()} for {self.user.username}"


class Message(models.Model):
    """Main message model tracking correspondence."""

    PRIORITE_CHOICES = [
        ('urgente', 'Urgent'),
        ('normale', 'Normale'),
        ('faible', 'Faible'),
    ]

    # Bureau d'Ordre info
    expediteur = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='messages_sent',
        null=True,
        blank=True
    )
    destinataire_prevue = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='messages_received',
        null=True,
        blank=True
    )

    # Message details
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    priorite = models.CharField(max_length=10, choices=PRIORITE_CHOICES, default='normale')
    date_creation = models.DateTimeField(auto_now_add=True)

    # Status tracking
    statut_actuel = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='non_lu'
    )

    # Direction/Division/Agent routing
    direction_envoyee = models.ForeignKey(
        Direction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages_envoyees'
    )
    division_envoyee = models.ForeignKey(
        Division,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages_envoyees'
    )
    agent_envoyee = models.ForeignKey(
        Agent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages_envoyees'
    )

    # File attachment
    fichier_attaché = models.FileField(
        upload_to='message_attachments/%Y/%m/%d/',
        null=True,
        blank=True
    )

    # Tracking fields
    est_supprime = models.BooleanField(default=False)
    date_suppression = models.DateTimeField(null=True, blank=True)
    supprime_par = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages_supprimes'
    )

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        """Override save to handle status logic."""
        if self.pk is None:
            # New message - set initial status
            self.statut_actuel = 'non_lu'
        super().save(*args, **kwargs)

    def mark_as_received(self, user):
        """Mark message as received by user and record timestamp."""
        from django.utils import timezone
        self.statut_actuel = 'recu'
        # Create or update status for this user
        MessageStatus.objects.update_or_create(
            message=self,
            user=user,
            defaults={'status': 'recu', 'viewed_at': timezone.now()}
        )
        self.save(update_fields=['statut_actuel'])

    def soft_delete(self, user):
        """Soft delete message for specific user."""
        self.est_supprime = True
        self.date_suppression = timezone.now()
        self.supprime_par = user
        self.save(update_fields=['est_supprime', 'date_suppression', 'supprime_par'])


class MessageHistory(models.Model):
    """Complete history of message transfers."""

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='history_entries')
    from_user = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='message_history_from'
    )
    to_user = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='message_history_to'
    )
    action = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Historique de message'
        verbose_name_plural = 'Historiques de message'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.timestamp} - {self.action} on {self.message.titre}"