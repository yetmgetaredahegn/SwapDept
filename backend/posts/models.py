from django.conf import settings
from django.db import models


class SwapPost(models.Model):
	owner = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		related_name="swap_posts",
		on_delete=models.CASCADE,
	)
	current_department = models.CharField(max_length=255)
	desired_department = models.CharField(max_length=255)
	year = models.PositiveSmallIntegerField()
	semester = models.PositiveSmallIntegerField()
	description = models.TextField(blank=True, default="")
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self):
		return f"{self.current_department} -> {self.desired_department}"
