
from .settings import *

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'POWER_BI_BACKUP' / 'railway_backup.sqlite3',
    }
}

