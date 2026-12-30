from rest_framework import serializers

from .models import Profile, SocialLink


class SocialLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialLink
        fields = ["title", "url"]


class ProfileSerializer(serializers.ModelSerializer):
    links = SocialLinkSerializer(many=True, read_only=True)

    class Meta:
        model = Profile
        fields = ["nickname", "photo", "about", "links"]
