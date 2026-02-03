from django.shortcuts import get_object_or_404
from rest_framework.generics import ListCreateAPIView

from posts.models import SwapPost
from .models import Comment
from .serializers import CommentSerializer


class PostCommentListCreateView(ListCreateAPIView):
	serializer_class = CommentSerializer

	def get_queryset(self):
		return Comment.objects.filter(post_id=self.kwargs["post_id"]).select_related(
			"user"
		)

	def perform_create(self, serializer):
		post = get_object_or_404(SwapPost, id=self.kwargs["post_id"])
		serializer.save(post=post, user=self.request.user)
