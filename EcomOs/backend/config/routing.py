from django.urls import path
from apps.observability.consumers import TraceConsumer

websocket_urlpatterns = [
    path('ws/traces/', TraceConsumer.as_asgi()),
]
