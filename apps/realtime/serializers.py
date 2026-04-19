from rest_framework import serializers


class RealtimeMessageSerializer(serializers.Serializer):
    type = serializers.CharField()
    payload = serializers.JSONField()
