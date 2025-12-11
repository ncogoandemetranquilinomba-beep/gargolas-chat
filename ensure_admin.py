
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'delasgargolas.settings')
django.setup()

from django.contrib.auth.models import User

username = "Tranquilino Mba"
try:
    u = User.objects.get(username=username)
    u.is_staff = True
    u.is_superuser = True
    u.save()
    print(f"User {username} updated to Admin.")
except User.DoesNotExist:
    User.objects.create_superuser(username, 'admin@example.com', 'password')
    print(f"User {username} created as Admin.")
