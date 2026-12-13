from django.conf import settings
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from .models import SITInquiry, SITInquiryReply


@receiver(pre_delete, sender=settings.AUTH_USER_MODEL)
def anonymize_deleted_requester(sender, instance, using, **kwargs):
    # Take the inquiry row locks before deleting replies, as status changes do.
    SITInquiry.objects.using(using).filter(user_id=instance.pk).update(goal="")
    SITInquiryReply.objects.using(using).filter(event__inquiry__user_id=instance.pk).delete()
