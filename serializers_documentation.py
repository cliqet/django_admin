from rest_framework import serializers

from django_admin.models.models_documentation import ModelDocumentation


class AdminModelDocumentationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelDocumentation
        exclude = ['created_at', 'updated_at']