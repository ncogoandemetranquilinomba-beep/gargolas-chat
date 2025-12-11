# 🟣 DeLasGargolas Chat v2.0

> **La evolución de la mensajería instantánea. Rápido, Seguro y Vibrante.**

![Status](https://img.shields.io/badge/Estado-Activo-success) ![Version](https://img.shields.io/badge/Versión-2.0-purple) ![License](https://img.shields.io/badge/Licencia-MIT-blue)

DeLasGargolas Chat es una plataforma de mensajería en tiempo real de próxima generación, diseñada para ofrecer una experiencia de usuario (UX) inmersiva y fluida. Construida con tecnologías robustas como Django Channels y estilizada con un diseño moderno "Glassmorphism" utilizando TailwindCSS, esta aplicación redefine la comunicación en redes locales y privadas.

---

## ✨ Características Principales

*   **⚡ Mensajería en Tiempo Real**: Comunicación instantánea impulsada por WebSockets (Django Channels).
*   **📱 Diseño "Mobile-First" Adaptativo**: Interfaz totalmente responsive optimizada para dispositivos modernos (Samsung A14, iPhone, etc.) con navegación inferior nativa.
*   **🔒 Privacidad Primero**:
    *   Salas de chat privadas y públicas.
    *   Indicadores de cifrado de extremo a extremo (simulado visualmente).
*   **🎨 UI/UX Premium**:
    *   **Modo Oscuro** nativo y persistente.
    *   Estética **Glassmorphism** (paneles translúcidos y desenfoques).
    *   Animaciones fluidas y micro-interacciones.
*   **📂 Compartir Multimedia**: Soporte para envío de imágenes y archivos.
*   **📞 Llamadas de Voz y Video**: Interfaz integrada para iniciar conferencias (UI implementada).

---

## 🛠️ Tecnologías Utilizadas

### Backend
*   **Python 3.10+**
*   **Django 5.x**: Framework web de alto nivel.
*   **Django Channels (Daphne)**: Manejo de protocolos asíncronos (WebSockets).
*   **SQLite**: Base de datos ligera para despliegue rápido.

### Frontend
*   **HTML5 & JavaScript ES6+**: Lógica del cliente sin pausas.
*   **TailwindCSS**: Framework de utilidad para diseños rápidos y consistentes.
*   **FontAwesome**: Iconografía vectorial.

---

## 🚀 Instalación y Despliegue

Sigue estos pasos para ejecutar el proyecto en tu máquina local:

### 1. Prerrequisitos
*   Tener instalado Python 3.8 o superior.
*   Tener `pip` (gestor de paquetes de Python).

### 2. Clonar y Configurar
```bash
# Navegar al directorio del proyecto
cd DeLasGargolas

# Instalar dependencias (se recomienda usar entorno virtual)
pip install django channels daphne
```

### 3. Ejecutar Migraciones
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Lanzar el Servidor
Para permitir conexiones desde otros dispositivos en tu red (LAN):
```bash
python manage.py runserver 0.0.0.0:8000
```
*Si el puerto 8000 está ocupado, prueba con 8080.*

### 5. Acceso
*   **Local**: `http://localhost:8000`
*   **Red (Móviles/Otros PCs)**: `http://<TU_IP_LOCAL>:8000` (Ej. `192.168.1.5:8000`)

---

## 📂 Estructura del Proyecto

```
DeLasGargolas/
├── chat/
│   ├── consumers.py    # Lógica de WebSockets (Chat en vivo)
│   ├── models.py       # Modelos de Datos (Usuarios, Mensajes, Salas)
│   ├── templates/      # Vistas HTML (index.html, landing.html)
│   └── views.py        # Controladores HTTP
├── delasgargolas/
│   ├── asgi.py         # Configuración del servidor asíncrono
│   └── settings.py     # Configuración global
└── manage.py           # Gestor de comandos Django
```

---

## 👥 Contribuidores
*   **Desarrollado por**: Froiland Meñana (Equipo DeLasGargolas)
*   **Rol**: Lead Developer & Architect

---

© 2025 DeLasGargolas Inc. Todos los derechos reservados.
