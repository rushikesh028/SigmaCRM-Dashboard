from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile,Organization
@receiver(post_save,sender=User)
def create_or_update_user_profile(sender,instance,created,**kwargs):
    profile,_=Profile.objects.get_or_create(user=instance,defaults={'role':'admin' if instance.is_superuser else 'sales_executive'})
    if not profile.organization_id:
        org,_=Organization.objects.get_or_create(slug='default',defaults={'name':'Default Organization'})
        profile.organization=org
        profile.save(update_fields=['organization'])
