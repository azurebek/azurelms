"""
ASGI config for core project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.conf import settings
from bot.miniapp_http import MiniAppBodyLimit
from core.websocket import BodyFreeOriginValidator
from messenger.command_http import MessengerBodyLimit
import messenger.routing
import classbook.routing

application = ProtocolTypeRouter({
    "http": MiniAppBodyLimit(MessengerBodyLimit(django_asgi_app)),
    "websocket": BodyFreeOriginValidator(
        AuthMiddlewareStack(URLRouter(
            messenger.routing.websocket_urlpatterns + classbook.routing.websocket_urlpatterns
        )),
        settings.WEBSOCKET_ALLOWED_ORIGINS,
    ),
})
