from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
	def create_user(self, telegram_id, **extra_fields):
		if telegram_id is None:
			raise ValueError("Users must have a telegram_id")

		user = self.model(telegram_id=telegram_id, **extra_fields)
		user.set_unusable_password()
		user.save(using=self._db)
		return user

	def create_superuser(self, telegram_id, **extra_fields):
		extra_fields.setdefault("is_staff", True)
		extra_fields.setdefault("is_superuser", True)
		extra_fields.setdefault("is_active", True)

		if extra_fields.get("is_staff") is not True:
			raise ValueError("Superuser must have is_staff=True")
		if extra_fields.get("is_superuser") is not True:
			raise ValueError("Superuser must have is_superuser=True")

		return self.create_user(telegram_id, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
	telegram_id = models.BigIntegerField(unique=True)
	username = models.CharField(max_length=255, null=True, blank=True)
	first_name = models.CharField(max_length=255, blank=True, default="")
	last_name = models.CharField(max_length=255, blank=True, default="")
	is_active = models.BooleanField(default=True)
	is_staff = models.BooleanField(default=False)

	USERNAME_FIELD = "telegram_id"
	REQUIRED_FIELDS = []

	objects = UserManager()

	def __str__(self):
		return f"{self.telegram_id}"
