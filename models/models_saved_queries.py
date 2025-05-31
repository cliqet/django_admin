from django.db import models

from django_admin.constants import (
    SAVED_QUERY_BUILDERS_CACHE_PREFIX,
    SAVED_RAW_QUERIES_CACHE_PREFIX,
)
from django_admin.models.models_main import BaseCachedModel


class SavedQueryBuilder(BaseCachedModel):
    CACHE_KEY_PREFIX = SAVED_QUERY_BUILDERS_CACHE_PREFIX
    admin_serializer = 'django_admin.serializers_saved_queries.SavedQueryBuilderSerializer'

    name = models.CharField(max_length=100, unique=True, help_text='The name of the query')
    query = models.JSONField(verbose_name='query')

    def __str__(self):
        return self.name


class SavedRawQuery(BaseCachedModel):
    CACHE_KEY_PREFIX = SAVED_RAW_QUERIES_CACHE_PREFIX
    admin_serializer = 'django_admin.serializers_saved_queries.SavedRawQuerySerializer'

    name = models.CharField(max_length=100, unique=True, help_text='The name of the query')
    query = models.TextField(verbose_name='query')

    def __str__(self):
        return self.name
