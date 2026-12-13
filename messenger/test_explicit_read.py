"""History and explicit read behavior shared by legacy and enhanced Messenger."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from aicontrol.models import FeatureFlag
from .models import ChatRoom, ChatRoomUserState, Message
from .views import _room_messages


class ExplicitReadTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.actor = users.create_user("read-test", email="read@example.test", is_staff=True)
        self.peer = users.create_user("read-peer", email="peer@example.test", is_staff=True)
        self.client.force_login(self.actor)
        self.room = self.create_room("private", "Birinchi")
        self.other = self.create_room("private", "Ikkinchi")
        self.history = reverse("messenger:get_room_messages", args=[self.room.pk])
        self.endpoint = reverse("messenger:mark_room_read", args=[self.room.pk])
        self.url = reverse("messenger:tutor") + f"?room={self.room.pk}"

    def create_room(self, kind, name):
        room = ChatRoom.objects.create(room_type=kind, name=name)
        room.participants.add(self.actor)
        if kind != "ai":
            room.participants.add(self.peer)
        return room

    def post(self, pk, client=None):
        return (client or self.client).post(self.endpoint, {"through_message_id": pk}, content_type="application/json")

    def unread(self):
        rooms = self.client.get(reverse("messenger:get_user_rooms")).json()["rooms"]
        return {r["id"]: r["unread_count"] for r in rooms}

    def test_no_read_side_effects_for_page_list_failed_and_valid_history(self):
        message = Message.objects.create(room=self.room, sender=self.peer, text="Salom")
        for enabled in (False, True):
            FeatureFlag.objects.update_or_create(slug="frontend_v1_messenger", defaults={"enabled": enabled})
            with CaptureQueriesContext(connection) as queries:
                page = self.client.get(self.url)
                self.assertContains(page, self.endpoint)
                self.assertContains(page, f"?room={self.other.pk}")
                self.assertContains(page, "js/messenger-read.js")
                self.assertNotContains(page, "bi-check2-all")
                self.assertNotContains(page, "Onlayn")
                self.assertEqual(self.client.get(self.history, {"before": "invalid"}).status_code, 400)
                self.assertEqual(self.client.get(self.history).status_code, 200)
                self.assertEqual(self.client.get(self.history, {"message": message.pk}).status_code, 200)
                self.assertEqual(self.unread(), {self.room.pk: 1, self.other.pk: 0})
            writes = [q["sql"].split()[0] for q in queries if "messenger_" in q["sql"]
                      and q["sql"].split()[0] in ("INSERT", "UPDATE", "DELETE")]
            self.assertEqual(writes, [])
            self.assertFalse(ChatRoomUserState.objects.exists())

    def test_latest_hundred_stable_on_same_timestamp_in_each_room_kind(self):
        for kind in ("ai", "private", "group"):
            room = self.create_room(kind, "Testing")
            previous = 0
            for count in (0, 1, 100, 101, 1000):
                Message.objects.bulk_create([
                    Message(room=room, sender=self.peer if kind != "ai" else None,
                            is_ai_response=kind == "ai", text=str(i))
                    for i in range(previous, count)
                ])
                room.messages.update(created_at=timezone.now())
                self.assertEqual([int(row.text) for row in _room_messages(room, self.actor)],
                                 list(range(max(0, count-100), count)))
                previous = count

    def test_monotonic_visible_anchor_excludes_own_deleted_and_later_messages(self):
        first = Message.objects.create(room=self.room, sender=self.peer, text="Birinchi")
        Message.objects.create(room=self.room, sender=self.actor, text="Mine")
        Message.objects.create(room=self.room, sender=self.peer, text="", is_deleted=True)
        second = Message.objects.create(room=self.room, sender=self.peer, text="Keyingi")
        Message.objects.filter(pk=first.pk).update(created_at=second.created_at - timedelta(seconds=10))
        self.assertEqual(self.unread()[self.room.pk], 2)
        self.assertEqual(self.post(first.pk).json()["unread_count"], 1)
        self.assertEqual(self.post(second.pk).json()["unread_count"], 0)
        other_device = Client()
        other_device.force_login(self.actor)
        self.assertEqual(self.post(first.pk, other_device).json()["unread_count"], 0)
        self.assertEqual(self.unread()[self.room.pk], 0)
        self.client.force_login(self.peer)
        self.assertEqual(self.unread()[self.room.pk], 1)

    def test_get_csrf_invalid_and_foreign_never_advance(self):
        foreign = Message.objects.create(room=self.other, sender=self.peer, text="Foreign")
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.actor)
        self.assertEqual(self.client.get(self.endpoint).status_code, 405)
        self.assertEqual(self.post(foreign.pk, csrf).status_code, 403)
        self.assertEqual(self.post(foreign.pk).status_code, 404)
        for invalid in (True, -1, "", 2**64):
            self.assertEqual(self.post(invalid).status_code, 400)
        self.room.participants.remove(self.actor)
        self.assertEqual(self.post(foreign.pk).status_code, 404)
        self.assertFalse(ChatRoomUserState.objects.exists())
