import json

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .auth import verify_telegram_init_data
from .models import User


class TelegramAuthView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		init_data = request.data.get("init_data")
		if not init_data:
			return Response({"detail": "init_data required"}, status=400)

		try:
			data = verify_telegram_init_data(init_data)
		except ValueError:
			return Response({"detail": "Invalid Telegram data"}, status=403)

		user_json = data.get("user")
		if not user_json:
			return Response({"detail": "Missing user"}, status=400)

		try:
			user_data = json.loads(user_json)
		except json.JSONDecodeError:
			return Response({"detail": "Invalid user JSON"}, status=400)

		user, created = User.objects.get_or_create(
			telegram_id=user_data["id"],
			defaults={
				"username": user_data.get("username"),
				"first_name": user_data.get("first_name", ""),
				"last_name": user_data.get("last_name", ""),
			},
		)

		if not created:
			user.username = user_data.get("username")
			user.first_name = user_data.get("first_name", "")
			user.last_name = user_data.get("last_name", "")
			user.save(update_fields=["username", "first_name", "last_name"])

		refresh = RefreshToken.for_user(user)

		return Response({
			"access": str(refresh.access_token),
			"refresh": str(refresh),
		})
