from rest_framework.viewsets import ModelViewSet

from .models import SwapPost
from .permissions import IsOwnerOrReadOnly
from .serializers import SwapPostSerializer


class SwapPostViewSet(ModelViewSet):
	queryset = SwapPost.objects.select_related("owner").all()
	serializer_class = SwapPostSerializer
	permission_classes = [IsOwnerOrReadOnly]

	def perform_create(self, serializer):
		serializer.save(owner=self.request.user)
