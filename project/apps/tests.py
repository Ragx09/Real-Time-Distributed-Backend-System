from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase
from apps.notifications.models import Notification
from apps.notifications.tasks import send_notification_task


User = get_user_model()


@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CHANNEL_LAYERS={"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}},
)
class ApiFlowTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            email="tester@example.com",
            password="supersecret123",
        )

    def authenticate(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "tester", "password": "supersecret123"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_login_and_create_event(self):
        self.authenticate()
        response = self.client.post(
            "/api/events/",
            {"event_type": "system", "title": "Deployed", "data": {"ok": True}},
            format="json",
        )
        self.assertEqual(response.status_code, 201)

    def test_send_notification_task(self):
        notification_id = send_notification_task(self.user.id, "Hello")
        self.assertTrue(Notification.objects.filter(id=notification_id).exists())
