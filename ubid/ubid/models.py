#ubid/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver


class User(AbstractUser):
    role = models.CharField(max_length=50, blank=True, null=True)
    contact = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='profile/', blank=True, null=True)
    
    class Meta:
        db_table = 'auth_user'
    
    def __str__(self):
        return self.username

# Signals to delete old avatar files when changed or deleted
@receiver(pre_save, sender=User)
def delete_old_avatar_on_change(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return
    old_file = old.avatar
    new_file = instance.avatar
    if old_file and old_file.name and old_file != new_file:
        try:
            old_file.delete(save=False)
        except Exception:
            pass

@receiver(post_delete, sender=User)
def delete_avatar_on_user_delete(sender, instance, **kwargs):
    if instance.avatar:
        try:
            instance.avatar.delete(save=False)
        except Exception:
            pass