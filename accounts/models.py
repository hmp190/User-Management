from django.contrib.auth.models import AbstractUser, Permission
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    permissions = models.ManyToManyField(
        Permission,
        blank=True,
        related_name='roles'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class CustomUser(AbstractUser):
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.username

    def get_role_permissions(self):
        """Return set of 'app_label.codename' strings from the assigned role."""
        if self.role:
            return set(
                self.role.permissions.values_list('codename', flat=True)
            )
        return set()

    def has_custom_perm(self, perm_codename):
        """Check by bare codename, e.g. 'add_customuser'."""
        return perm_codename in self.get_role_permissions()

    def has_perm(self, perm, obj=None):
        # Superusers always pass
        if self.is_active and self.is_superuser:
            return True

        # Standard Django permission check (groups / user_permissions)
        if super().has_perm(perm, obj):
            return True

        # Role-based check – perm arrives as 'app_label.codename'
        codename = perm.split('.')[-1] if '.' in perm else perm
        return codename in self.get_role_permissions()