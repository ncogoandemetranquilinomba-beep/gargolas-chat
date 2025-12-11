
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from chat.models import Message, Room, UserProfile
from django.contrib.auth.models import User

class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        print(f"DEBUG: WebSocket Attempting Connection from {self.scope['client']}")
        self.room_group_name = 'global_chat_lobby'
        self.username = None
        self.personal_group = None

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"DEBUG: WebSocket Accepted: {self.channel_name}")

    async def disconnect(self, close_code):
        print(f"DEBUG: WebSocket Disconnected. Code: {close_code} User: {self.username}")
        if self.username:
            await self.update_user_status(self.username, False)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'presence_update',
                    'username': self.username,
                    'status': 'offline'
                }
            )
            # Leave personal group
            if self.personal_group:
                 await self.channel_layer.group_discard(
                    self.personal_group,
                    self.channel_name
                )

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            print("ERROR: Failed to decode JSON")
            return

        msg_type = data.get('type', 'chat_message')
        
        if msg_type == 'join':
            self.username = data.get('sender')
            print(f"DEBUG: JOIN Handshake received for {self.username}")
            if self.username:
                # Add to personal group for private messages
                self.personal_group = f"user_{self.username}"
                await self.channel_layer.group_add(
                    self.personal_group,
                    self.channel_name
                )

                await self.update_user_status(self.username, True)
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'presence_update',
                        'username': self.username,
                        'status': 'online'
                    }
                )

        elif msg_type == 'typing':
            # Forward typing status
            sender = data.get('sender') # Assuming sender is always present for typing events
            target = data.get('target', 'Sala General')
            is_typing = data.get('is_typing', False)
            
            payload = {
                'type': 'typing',
                'sender': sender,
                'target': target,
                'is_typing': is_typing,
                'is_private': data.get('is_private', False)
            }

            if data.get('is_private', False):
                # Send to specific user
                await self.channel_layer.group_send(f"user_{target}", payload)
            else:
                # Broadcast to room (general)
                await self.channel_layer.group_send(self.room_group_name, payload)
        
        elif msg_type == 'chat_message':
            message = data.get('message')
            sender = data.get('sender', 'Anonymous')
            target = data.get('target', None) # New field for private/room targeting
            attachment_url = data.get('attachment_url', None)

            if target and target != "Sala General":
                # Private Message logic
                # Send to target's personal group
                await self.channel_layer.group_send(
                    f"user_{target}",
                    {
                        'type': 'chat_message',
                        'message': message,
                        'sender': sender,
                        'attachment_url': attachment_url,
                        'is_private': True,
                        'target': target
                    }
                )
                # Also send back to sender so they see it
                await self.channel_layer.group_send(
                    f"user_{sender}",
                    {
                        'type': 'chat_message',
                        'message': message,
                        'sender': sender,
                        'attachment_url': attachment_url,
                        'is_private': True,
                        'target': target
                    }
                )
            else:
                # Global Broadcast
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message',
                        'message': message,
                        'sender': sender,
                        'attachment_url': attachment_url,
                        'is_private': False,
                        'target': 'Sala General'
                    }
                )
        
        elif msg_type == 'signal_message':
            target = data.get('target')
            sender = data.get('sender')
            signal_data = data.get('data')
            
            # Route signal to specific target if possible
            if target:
                 await self.channel_layer.group_send(
                    f"user_{target}",
                    {
                        'type': 'signal_message',
                        'sender': sender,
                        'target': target,
                        'data': signal_data
                    }
                )

    async def typing(self, event):
        await self.send(text_data=json.dumps(event))

    async def presence_update(self, event):
        await self.send(text_data=json.dumps(event))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def update_user_status(self, username, is_online):
        user, _ = UserProfile.objects.get_or_create(username=username)
        user.is_online = is_online
        user.save()
    async def signal_message(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def update_user_status(self, username, is_online):
        try:
            # We are using UserProfile with just 'username' field in this simple app version, 
            # or User model. Previous code used UserProfile directly.
            # Adapting to previous usage:
            user, _ = UserProfile.objects.get_or_create(username=username)
            user.is_online = is_online
            user.save()
        except Exception as e:
            print(f"Error updating status: {e}")
