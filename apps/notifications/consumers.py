from channels.generic.websocket import AsyncJsonWebsocketConsumer


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if not user or user.is_anonymous:
            await self.close(code=4401)
            return
        self.user_group = f"user_{user.id}"
        await self.channel_layer.group_add(self.user_group, self.channel_name)
        await self.channel_layer.group_add("broadcast_notifications", self.channel_name)
        await self.accept()
        await self.send_json({"type": "connection", "payload": {"status": "connected"}})

    async def disconnect(self, close_code):
        user_group = getattr(self, "user_group", None)
        if user_group:
            await self.channel_layer.group_discard(user_group, self.channel_name)
            await self.channel_layer.group_discard("broadcast_notifications", self.channel_name)

    async def receive_json(self, content, **kwargs):
        if content.get("type") == "ping":
            await self.send_json({"type": "pong", "payload": {}})

    async def push_message(self, event):
        await self.send_json(
            {"type": event["message_type"], "payload": event["payload"]}
        )
