from django.conf import settings
from django.db import models

from posts.models import SwapPost


class Comment(models.Model):
	post = models.ForeignKey(
		SwapPost,
		related_name="comments",
		on_delete=models.CASCADE,
	)
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		related_name="comments",
		on_delete=models.CASCADE,
	)
	content = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["created_at"]

	def __str__(self):
		return f"Comment {self.id} on post {self.post_id}"
