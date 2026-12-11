from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .context_processors import NAV_CACHE_KEY
from .models import CustomPage, Page, SiteSettings


@receiver([post_save, post_delete], sender=Page)
@receiver([post_save, post_delete], sender=CustomPage)
def clear_nav_cache(**kwargs):
    cache.delete(NAV_CACHE_KEY)


@receiver(post_save, sender=SiteSettings)
def clear_settings_cache(**kwargs):
    cache.delete(SiteSettings.CACHE_KEY)
