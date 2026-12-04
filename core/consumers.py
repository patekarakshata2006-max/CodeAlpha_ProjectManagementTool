
import json

from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

from .models import ProjectMember


class NotificationConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        user = self.scope['user']

        if not user.is_authenticated:
            await self.close()
            return

        self.group_name = f'user_{user.id}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    async def live_event(self, event):
        await self.send_json({
            'type': event['event_type'],
            'data': event['data'],
        })


class ProjectConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        user = self.scope['user']
        self.project_id = self.scope['url_route']['kwargs']['project_id']

        if not user.is_authenticated:
            await self.close()
            return

        if not await self.is_project_member(user.id, self.project_id):
            await self.close()
            return

        self.group_name = f'project_{self.project_id}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    @database_sync_to_async
    def is_project_member(self, user_id, project_id):
        return ProjectMember.objects.filter(
            user_id=user_id,
            project_id=project_id
        ).exists()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    async def live_event(self, event):
        await self.send_json({
            'type': event['event_type'],
            'data': event['data'],
        })
