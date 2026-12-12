import signal
import time
import uuid
from threading import Event

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from aicontrol.models import WorkerHeartbeat
from messenger.delivery import pump
from messenger.models import ChatEventDelivery, ChatEventOutbox
from messenger.runtime import heartbeat


class Command(BaseCommand):
    help = "Publish retryable Messenger events. Without --loop process one pair of jobs."

    def add_arguments(self, parser):
        parser.add_argument("--loop", action="store_true")

    def handle(self, *args, **options):
        stop = Event()
        instance = uuid.uuid4()
        if options["loop"]:
            for sig in (signal.SIGTERM, signal.SIGINT):
                signal.signal(sig, lambda *_: stop.set())
        next_heartbeat = 0
        while not stop.is_set():
            close_old_connections()
            if time.monotonic() >= next_heartbeat:
                heartbeat("events", instance)
                WorkerHeartbeat.record("messenger-events")
                next_heartbeat = time.monotonic() + 25
            busy = pump(ChatEventOutbox) | pump(ChatEventDelivery)
            if not options["loop"]:
                break
            if not busy:
                stop.wait(2)
