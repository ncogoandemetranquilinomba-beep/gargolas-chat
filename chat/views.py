
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.files.storage import FileSystemStorage
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from .models import UserProfile, StatusUpdate, Room, Message

def index(request):
    return render(request, 'chat/index.html')

def landing(request):
    return render(request, 'chat/landing.html')

@csrf_exempt
def mock_upload(request):
    if request.method == 'POST' and request.FILES.get('file'):
        myfile = request.FILES['file']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        uploaded_file_url = fs.url(filename)
        return JsonResponse({'status': 'ok', 'url': uploaded_file_url})
    return JsonResponse({'status': 'error'}, status=400)

@csrf_exempt
def upload_status(request):
    if request.method == 'POST' and request.FILES.get('image'):
        # For prototype: auto-create user if username provided, else assume Anonymous/first user
        username = request.POST.get('username', 'Anonymous')
        user, _ = User.objects.get_or_create(username=username)
        
        image = request.FILES['image']
        caption = request.POST.get('caption', '')
        
        status = StatusUpdate.objects.create(user=user, image=image, caption=caption)
        
        return JsonResponse({'status': 'ok', 'image_url': status.image.url})
    return JsonResponse({'status': 'error'}, status=400)

@csrf_exempt
def update_profile(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        user, _ = User.objects.get_or_create(username=username)
        
        # Ensure profile exists
        profile, _ = UserProfile.objects.get_or_create(user=user)
        
        if request.FILES.get('avatar'):
            profile.avatar = request.FILES['avatar']
        
        if request.POST.get('status_text'):
            profile.status_text = request.POST.get('status_text')
            
        profile.save()
        
@csrf_exempt
def upload_audio(request):
    if request.method == 'POST' and request.FILES.get('audio'):
        audio_file = request.FILES['audio']
        fs = FileSystemStorage()
        filename = fs.save(f"audio/{audio_file.name}", audio_file)
        url = fs.url(filename)
        return JsonResponse({'status': 'ok', 'url': url})
    return JsonResponse({'status': 'error'}, status=400)

def get_users(request):
    users = User.objects.all()
    data = []
    
    # Demo Mappings
    for i, u in enumerate(users):
        avatar = ''
        if hasattr(u, 'profile') and u.profile.avatar:
            avatar = u.profile.avatar.url
        
        data.append({
            'username': u.username,
            'avatar': avatar,
            'is_online': getattr(u.profile, 'is_online', False) if hasattr(u, 'profile') else False
        })


    return JsonResponse({'users': data})

@csrf_exempt
def admin_create_room(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if Room.objects.filter(name=name).exists():
             return JsonResponse({'status': 'error', 'message': 'Room exists'})
        Room.objects.create(name=name, is_private=False)
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'})

@csrf_exempt
def admin_delete_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        try:
            u = User.objects.get(username=username)
            if u.is_superuser:
                 return JsonResponse({'status': 'error', 'message': 'Cannot delete admin'})
            u.delete()
            return JsonResponse({'status': 'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found'})
            
    return JsonResponse({'status': 'error'})
@csrf_exempt
def login_api(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        ip = request.META.get('REMOTE_ADDR')
        print(f"DEBUG: Login Attempt - User: {username}, IP: {ip}")
        
        # Security: "Tranquilino Mba" only allowed from Host IP
        # We allow localhost and the known LAN IP of the host
        ALLOWED_ADMIN_IPS = ['127.0.0.1', '172.19.69.1']
        
        is_admin = False
        if username == "Tranquilino Mba":
            if ip not in ALLOWED_ADMIN_IPS:
                print(f"WARN: Admin Access Denied for IP {ip}")
                return JsonResponse({'status': 'error', 'message': 'Acceso Denegado: Solo el equipo anfitrión puede ser Administrador.'})
            is_admin = True
            print("DEBUG: Admin Identified")
            
        # Create or Get User
        user, created = User.objects.get_or_create(username=username)
        
        # Ensure UserProfile exists
        if not hasattr(user, 'profile'):
            UserProfile.objects.create(user=user)
        
        # Make sure only rightful admin is staff
        if is_admin:
            user.is_staff = True
            user.is_superuser = True
        else:
            # Prevent imposters from having staff status if they somehow claimed the name before
            if username == "Tranquilino Mba": 
                 user.is_staff = False
        
        user.save()
        
        return JsonResponse({'status': 'ok', 'is_admin': is_admin, 'username': username})

    return JsonResponse({'status': 'error'})

@csrf_exempt
def admin_room_action(request):
    if request.method == 'POST':
        # Double check IP for sensitive actions
        ip = request.META.get('REMOTE_ADDR')
        ALLOWED_ADMIN_IPS = ['127.0.0.1', '172.19.69.1']
        
        # If user tries to create/delete room, verify IP again
        if ip not in ALLOWED_ADMIN_IPS:
             return JsonResponse({'status': 'error', 'message': 'Unauthorized IP'})

        action = request.POST.get('action')
        room_name = request.POST.get('room_name')
        target_username = request.POST.get('target_username')
        
        try:
            # Flexible room lookup: by name or allow 'Sala General' to map to a default if needed
            # For simplicity, we assume rooms created via these APIs exist in DB.
            # If 'Sala General' doesn't exist in DB yet, create it.
            room, _ = Room.objects.get_or_create(name=room_name)
            
            if action == 'delete_room':
                room.delete()
                return JsonResponse({'status': 'ok', 'message': 'Room deleted'})
            
            target_user = User.objects.get(username=target_username)
            
            if action == 'add_user':
                room.participants.add(target_user)
            elif action == 'remove_user':
                room.participants.remove(target_user)
            elif action == 'promote_user':
                # Toggle staff status
                target_user.is_staff = not target_user.is_staff
                target_user.save()
            
            return JsonResponse({'status': 'ok'})
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
            
    return JsonResponse({'status': 'error'})

@csrf_exempt
def api_history(request):
    username = request.GET.get('username')
    target = request.GET.get('target')
    
    if not username or not target:
        return JsonResponse({'status': 'error', 'message': 'Missing params'})
        
    try:
        if target == "Sala General":
            room = Room.objects.get(name="Sala General")
        else:
            names = sorted([username, target])
            room_name = f"dm_{names[0]}_{names[1]}"
            room = Room.objects.get(name=room_name)
            
        messages = room.messages.order_by('-timestamp')[:50] # Last 50 messages
        data = []
        for m in reversed(messages):
            content = m.content
            att_url = None
            if content and "||ATTACHMENT::" in content:
                parts = content.split("||ATTACHMENT::")
                content = parts[0]
                att_url = parts[1]
            
            data.append({
                'sender': m.sender.username,
                'message': content,
                'attachment_url': att_url,
                'timestamp': m.timestamp.isoformat(),
                'is_private': room.is_private,
                'target': target 
            })
        return JsonResponse({'status': 'ok', 'messages': data})
        
    except Room.DoesNotExist:
        return JsonResponse({'status': 'ok', 'messages': []})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})
