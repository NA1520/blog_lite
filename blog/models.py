from django.db import models
from django.contrib.auth.models import User
from django.db.models import F
from django.db import transaction


class Post(models.Model):
    title = models.CharField(max_length=255)
    body = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def increment_views(self):
        with transaction.atomic():
            self.views_count = F('views_count') + 1
            self.save(update_fields=['views_count'])

    def __str__(self):
        return self.title


class SubPost(models.Model):
    title = models.CharField(max_length=255)
    body = models.TextField()
    post = models.ForeignKey(Post, related_name='subposts', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"SubPost: {self.title}"


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, related_name='likes', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'post')
