
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'delasgargolas.settings')
django.setup()

from django.contrib.auth.models import User
from chat.models import UserProfile

username = "Tranquilino Mba"
if not User.objects.filter(username=username).exists():
    u = User.objects.create_superuser(username, 'admin@example.com', 'adminpass')
    UserProfile.objects.create(user=u, status_text="Administrador Supremo")
    print(f"User {username} created")
else:
    print(f"User {username} already exists")
