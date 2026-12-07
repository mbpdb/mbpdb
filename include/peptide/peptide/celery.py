# celery.py
from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from celery.signals import worker_init

# set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'peptide.settings')

# No broker= here: the broker comes from CELERY_BROKER_URL in settings.py
# (redis on 127.0.0.1, inside this container). A hard-coded
# broker='redis://redis:6379/0' used to sit here and was silently overridden by
# the settings value, until Celery 5.7 made the constructor argument win. Every
# search then tried to reach a nonexistent host named 'redis' and returned 500.
app = Celery('peptide')

app.config_from_object('django.conf:settings', namespace='CELERY')

@worker_init.connect
def worker_init(**kwargs):
    # Drop privileges when worker starts
    try:
        import pwd
        celery_user = pwd.getpwnam('celery_user')
        os.setuid(celery_user.pw_uid)
    except (ImportError, KeyError):
        pass

app.autodiscover_tasks()