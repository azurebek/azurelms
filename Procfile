release: python manage.py migrate --noinput
web: daphne -b 0.0.0.0 -p $PORT --websocket-max-message-size 65536 --websocket-max-frame-size 65536 core.asgi:application
worker: celery -A core worker -l info
beat: celery -A core beat -l info
outbox: python manage.py telegram_outbox --loop
messenger: python manage.py messenger_event_outbox --loop
