
from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.FileField(upload_to='avatars/', blank=True, null=True)
    status_text = models.CharField(max_length=255, default="Disponible")
    is_online = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username

class Room(models.Model):
    name = models.CharField(max_length=255, unique=True, blank=True, null=True)
    is_private = models.BooleanField(default=False)
    participants = models.ManyToManyField(User, related_name='rooms', blank=True)
    
    def __str__(self):
        return self.name or f"Private Room {self.id}"

class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(blank=True, null=True)
    attachment = models.FileField(upload_to='attachments/', blank=True, null=True)
    
    # New Core Fields
    msg_type = models.CharField(max_length=20, default='text') # text, image, audio, video, call_log
    is_delivered = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    reaction = models.CharField(max_length=50, blank=True, null=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username}: {self.content[:20]}"

class StatusUpdate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='statuses')
    image = models.FileField(upload_to='status_images/')
    caption = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Status by {self.user.username}"
