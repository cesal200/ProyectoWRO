import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path
from danceapp.consumers import VoiceConsumer

# Establecer las configuraciones de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cyberpuppets.settings')

# Inicializar la aplicación ASGI de Django lo antes posible
django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    # Enrutador para peticiones HTTP normales (vistas, admin, etc.)
    "http": django_asgi_app,
    
    # Enrutador para conexiones WebSocket (Motor de voz Vosk)
    "websocket": AuthMiddlewareStack(
        URLRouter([
            # CAMBIO CLAVE: Se usa .as_asgi() en lugar de .as_view()
            path("ws/voice/", VoiceConsumer.as_asgi()),
        ])
    ),
})