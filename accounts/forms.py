from django import forms
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from .models import CustomUser, Role


def get_user_management_permissions():
    """
    Return exactly the 8 CRUD permissions for CustomUser and Role.
    We filter by content_type app_label + model name to be precise.
    """
    user_ct = ContentType.objects.get_for_model(CustomUser)
    role_ct = ContentType.objects.get_for_model(Role)

    return Permission.objects.filter(
        content_type__in=[user_ct, role_ct],
        codename__in=[
            'add_customuser', 'change_customuser', 'delete_customuser', 'view_customuser',
            'add_role',       'change_role',       'delete_role',       'view_role',
        ]
    ).order_by('content_type__model', 'codename')


class UserCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name',
                  'phone', 'role', 'password', 'is_active']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name',
                  'phone', 'role', 'is_active']


class RoleForm(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        queryset=get_user_management_permissions(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Assign Permissions",
    )

    class Meta:
        model = Role
        fields = ['name', 'permissions']