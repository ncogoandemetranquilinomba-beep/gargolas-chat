
import json
import asyncio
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
        
        if msg_type == 'ping':
            await self.send(text_data=json.dumps({'type': 'pong'}))
            return

        if msg_type == 'join':
            self.username = data.get('sender')
            print(f"DEBUG: JOIN Handshake received for {self.username}")
            if self.username:
                self.personal_group = f"user_{self.username}"
                await self.channel_layer.group_add(self.personal_group, self.channel_name)
                
                # Check for offline messages
                await self.deliver_offline_messages(self.username)

                await self.update_user_status(self.username, True)
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {'type': 'presence_update', 'username': self.username, 'status': 'online'}
                )

        elif msg_type == 'typing':
            sender = data.get('sender')
            target = data.get('target', 'Sala General')
            is_typing = data.get('is_typing', False)
            is_private = data.get('is_private', False)
            
            payload = {'type': 'typing', 'sender': sender, 'target': target, 'is_typing': is_typing, 'is_private': is_private}
            
            group = f"user_{target}" if is_private else self.room_group_name
            await self.channel_layer.group_send(group, payload)
        
        elif msg_type == 'mark_read':
            target_sender = data.get('target')
            if target_sender:
                await self.ack_read_messages(target_sender, self.username)
                await self.channel_layer.group_send(f"user_{target_sender}", {
                    'type': 'receipt_update', 'reader': self.username, 'room': self.personal_group
                })

        elif msg_type == 'chat_message':
            message = data.get('message')
            sender = data.get('sender', 'Anonymous')
            target = data.get('target', None) 
            attachment_url = data.get('attachment_url', None)
            m_type = data.get('msg_type', 'text')
            
            is_private = (target and target != "Sala General")
            target_group = f"user_{target}" if is_private else self.room_group_name

            # 1. STORE
            msg_obj = await self.save_message(sender, target, message, attachment_url, msg_type=m_type, is_delivered=False)
            
            # Payload
            payload = {
                'type': 'chat_message', 'message': message, 'sender': sender,
                'attachment_url': attachment_url, 'msg_type': m_type,
                'is_private': is_private, 'target': target if is_private else 'Sala General',
                'timestamp': str(msg_obj.timestamp) if msg_obj else None
            }

            # 2. FORWARD
            is_target_online = True
            if is_private: is_target_online = await self.check_user_online(target)
            
            if is_private:
                await self.channel_layer.group_send(target_group, payload)
                await self.channel_layer.group_send(f"user_{sender}", payload)
            else:
                await self.channel_layer.group_send(self.room_group_name, payload)

            # 3. UPDATE DELIVERED
            if not is_private or is_target_online:
                if msg_obj: await self.mark_as_delivered(msg_obj.id)
        
        elif msg_type == 'signal_message':
             # ... (Signal logic remains same, heavily omitted for brevity but should exist)
             target = data.get('target')
             sender = data.get('sender')
             signal_data = data.get('data')
             if target:
                 await self.channel_layer.group_send(f"user_{target}", {
                     'type': 'signal_message', 'sender': sender, 'target': target, 'data': signal_data
                 })

    # ... (Handlers keep same) ...
    async def typing(self, event): await self.send(text_data=json.dumps(event))
    async def presence_update(self, event): await self.send(text_data=json.dumps(event))
    async def chat_message(self, event): await self.send(text_data=json.dumps(event))
    async def signal_message(self, event): await self.send(text_data=json.dumps(event))

    async def receipt_update(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def ack_read_messages(self, sender_username, reader_username):
        try:
            users = sorted([sender_username, reader_username])
            room_name = f"dm_{users[0]}_{users[1]}"
            room = Room.objects.get(name=room_name)
            Message.objects.filter(room=room, sender__username=sender_username, is_read=False).update(is_read=True)
        except: pass



    # RE-IMPLEMENTED logic to handle the async/sync bridge for delivery properly
    # I will split this into "get_offline_messages" -> return list -> "send loop" -> "mark delivered"

    async def deliver_offline_messages(self, username):
        messages = await self.get_undelivered_json(username)
        for msg in messages:
            # Send to THIS socket directly
            await self.send(text_data=json.dumps(msg['payload']))
            # Mark delivered
            await self.mark_as_delivered(msg['id'])

    @database_sync_to_async
    def get_undelivered_json(self, username):
        data = []
        try:
            user = User.objects.get(username=username)
            rooms = Room.objects.filter(participants=user, is_private=True)
            msgs = Message.objects.filter(room__in=rooms, is_delivered=False).exclude(sender=user)
            for m in msgs:
                payload = {
                    'type': 'chat_message',
                    'message': m.content.split('||ATTACHMENT::')[0] if m.content else "",
                    'sender': m.sender.username,
                    'attachment_url': m.content.split('||ATTACHMENT::')[1] if (m.content and '||ATTACHMENT::' in m.content) else None,
                    'is_private': True,
                    'target': username,
                    'timestamp': str(m.timestamp)
                }
                data.append({'id': m.id, 'payload': payload})
        except: pass
        return data

    @database_sync_to_async
    def check_user_online(self, username):
        try:
            return UserProfile.objects.get(user__username=username).is_online
        except: return False

    @database_sync_to_async
    def mark_as_delivered(self, msg_id):
        try:
            Message.objects.filter(id=msg_id).update(is_delivered=True)
        except: pass

    @database_sync_to_async
    def update_user_status(self, username, is_online):
        try:
            user = User.objects.get(username=username)
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.is_online = is_online
            profile.save()
        except: pass

    @database_sync_to_async
    def save_message(self, sender_username, target_username, content, attachment_url, msg_type='text', is_delivered=False):
        try:
            sender_user = User.objects.get(username=sender_username)
            if not target_username or target_username == "Sala General":
                room, _ = Room.objects.get_or_create(name="Sala General", defaults={'is_private': False})
            else:
                users = sorted([sender_username, target_username])
                room, _ = Room.objects.get_or_create(name=f"dm_{users[0]}_{users[1]}", defaults={'is_private': True})
                if room.participants.count() < 2:
                    try:
                        target_user = User.objects.get(username=target_username)
                        room.participants.add(sender_user, target_user)
                    except: pass
            
            final_content = content or ""
            if attachment_url: final_content += f"||ATTACHMENT::{attachment_url}"
            
            return Message.objects.create(
                room=room, 
                sender=sender_user, 
                content=final_content, 
                msg_type=msg_type,
                is_delivered=is_delivered
            )
        except Exception as e:
            print(f"Save Error: {e}")
            return None
