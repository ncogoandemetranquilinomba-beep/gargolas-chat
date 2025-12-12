# GARGOLAS SYSTEM v2.0 // SECURE COMMUNICATION PLATFORM

**Arquitectura Moderna de Mensajería Descentralizada con Persistencia SQLite y WebRTC.**

## 1. Arquitectura del Sistema

Este proyecto es una aplicación de chat en tiempo real construida sobre **Django Channels** (ASGI) y **Websockets**, diseñada para robustez, seguridad y persistencia de datos.

### Stack Tecnológico:
*   **Backend:** Python 3.10+ (Django 4.x), Daphne (ASGI Server).
*   **Real-time Layer:** Django Channels + Redis (o InMemoryChannelLayer para dev).
*   **Base de Datos:** SQLite3 (Persistencia de mensajes y usuarios).
*   **Frontend:** HTML5, TailwindCSS, Vanilla JS (sin frameworks pesados).
*   **Multimedia:** API WebRTC (Calls), Web Audio API (Notifications).

### Flujo de Datos (Store-and-Forward):
El sistema utiliza un patrón de **Persistencia Primero**:
1.  Frontend envía mensaje por WebSocket.
2.  Backend recibe el JSON.
3.  **INSERT SQL:** El mensaje se guarda en DB con `is_delivered=False`.
4.  Backend verifica si el destinatario está conectado (Redis/Channel Layer).
    *   **Si Online:** Envía el mensaje y actualiza DB a `is_delivered=True`.
    *   **Si Offline:** El mensaje queda en espera. Al reconectarse el usuario, el método `deliver_offline_messages` entrega el paquete acumulado.

---

## 2. Instalación y Ejecución

### Prerrequisitos:
*   Python 3.10 o superior.
*   pip (Gestor de paquetes).

### Comandos de Inicio:
```bash
# 1. Crear entorno virtual (Recomendado)
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Aplicar migraciones de base de datos
python manage.py makemigrations
python manage.py migrate

# 4. Iniciar Servidor (Accesible en LAN)
python manage.py runserver 0.0.0.0:8000
```

---

## 3. Esquema de Base de Datos

### Tabla `auth_user` (Django Default)
*   **id:** Integer Primary Key.
*   **username:** Unique Identifier.
*   **password:** PBKDF2 Hash.

### Tabla `chat_message`
Almacena el historial completo de conversaciones.

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer | PK |
| `sender_id` | FK (User) | Remitente |
| `room_id` | FK (Room) | Sala (General o Privada) |
| `content` | Text | Contenido del mensaje |
| `msg_type` | Varchar | 'text', 'image', 'audio', 'call_log' |
| `is_delivered`| Boolean | Estado de entrega al socket |
| `is_read` | Boolean | Estado de lectura (Blue ticks) |
| `timestamp` | Datetime | Fecha de creación |

---

## 4. Mapa del Proyecto

```
DeLasGargolas/
├── chat/
│   ├── consumers.py      # Lógica CORE de WebSockets (Receive, Save, Send)
│   ├── models.py         # Definición de tablas SQL
│   ├── views.py          # API Endpoints (Login, Uploads, History)
│   ├── urls.py           # Rutas HTTP (/app, /welcome)
│   └── templates/
│       └── chat/
│           ├── index.html       # Aplicación Web (Chat UI)
│           └── landing.html     # Página de Marketing (Entrada)
├── delasgargolas/        # Configuración del Proyecto (settings.py, asgi.py)
├── media/                # Almacenamiento de avatares, audios y fotos
├── db.sqlite3            # Archivo físico de Base de Datos
└── manage.py             # CLI Django
```

---

## 5. Protocolo de Seguridad "Zero-Trust"

El frontend implementa una pasarela de permisos estricta:
1.  Al cargar, **bloquea** toda interacción.
2.  Solicita explícitamente:
    *   Acceso a Micrófono/Cámara (getUserMedia).
    *   Desbloqueo de AudioContext (para autoplay en Safari/iOS).
3.  Solo tras la aprobación del usuario se establece la conexión WebSocket.
4.  Si se detecta HTTP en LAN, muestra instrucciones para `chrome://flags` para bypass de seguridad.

---
**© 2025 GARGOLAS SYSTEM DEV TEAM**
