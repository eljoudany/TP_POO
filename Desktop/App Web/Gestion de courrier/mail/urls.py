from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomUserViewSet, DirectionViewSet, DivisionViewSet, AgentViewSet, MessageViewSet, MessageStatusViewSet, MessageHistoryViewSet

router = DefaultRouter()
router.register(r'users', CustomUserViewSet)
router.register(r'directions', DirectionViewSet)
router.register(r'divisions', DivisionViewSet)
router.register(r'agents', AgentViewSet)
router.register(r'messages', MessageViewSet)
router.register(r'message-status', MessageStatusViewSet)
router.register(r'message-history', MessageHistoryViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]