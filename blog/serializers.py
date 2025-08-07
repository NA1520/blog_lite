from rest_framework import serializers
from .models import Post, SubPost, Like
from django.db import transaction


class SubPostSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = SubPost
        fields = ['id', 'title', 'body', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class PostSerializer(serializers.ModelSerializer):
    subposts = SubPostSerializer(many=True, required=False)
    author = serializers.StringRelatedField(read_only=True)
    likes_count = serializers.IntegerField(read_only=True)
    views_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = ['id', 'title', 'body', 'author', 'created_at', 'updated_at', 'subposts', 'likes_count', 'views_count']
        read_only_fields = ['created_at', 'updated_at', 'author', 'likes_count', 'views_count']

    def create(self, validated_data):
        subposts_data = validated_data.pop('subposts', [])
        user = self.context['request'].user
        with transaction.atomic():
            post = Post.objects.create(author=user, **validated_data)
            for sp_data in subposts_data:
                SubPost.objects.create(post=post, **sp_data)
        return post

    def update(self, instance, validated_data):
        subposts_data = validated_data.pop('subposts', None)

        with transaction.atomic():
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()

            if subposts_data is not None:
                # Collect existing subposts ids
                existing_ids = [sp.id for sp in instance.subposts.all()]
                sent_ids = [sp.get('id') for sp in subposts_data if sp.get('id')]

                # Delete subposts that are not in sent list
                for subpost_id in existing_ids:
                    if subpost_id not in sent_ids:
                        instance.subposts.filter(id=subpost_id).delete()

                # Update or create subposts
                for sp_data in subposts_data:
                    sp_id = sp_data.get('id', None)
                    if sp_id:
                        sp_instance = instance.subposts.filter(id=sp_id).first()
                        if sp_instance:
                            for attr, value in sp_data.items():
                                if attr != 'id':
                                    setattr(sp_instance, attr, value)
                            sp_instance.save()
                    else:
                        SubPost.objects.create(post=instance, **sp_data)

        return instance


class LikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = ['id', 'user', 'post']
        read_only_fields = ['id', 'user', 'post']
