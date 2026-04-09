from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from .models import CustomUser, Role
from .forms import UserCreateForm, UserUpdateForm, RoleForm


# ── Permission helpers ─────────────────────────────────────────────────────────

def check_perm(user, codename):
    if user.is_superuser or user.has_perm(f'accounts.{codename}'):
        return True
    raise PermissionDenied


def user_perms(user):
    su = user.is_superuser
    return {
        'can_add_user':    su or user.has_perm('accounts.add_customuser'),
        'can_change_user': su or user.has_perm('accounts.change_customuser'),
        'can_delete_user': su or user.has_perm('accounts.delete_customuser'),
        'can_view_user':   su or user.has_perm('accounts.view_customuser'),
        'can_add_role':    su or user.has_perm('accounts.add_role'),
        'can_change_role': su or user.has_perm('accounts.change_role'),
        'can_delete_role': su or user.has_perm('accounts.delete_role'),
        'can_view_role':   su or user.has_perm('accounts.view_role'),
    }


def get_grouped_permissions():
   
    user_ct = ContentType.objects.get_for_model(CustomUser)
    role_ct = ContentType.objects.get_for_model(Role)

    ACTION_META = {
        'add':    {'label': 'Add',    'badge': 'bg-success',           'icon': '➕'},
        'change': {'label': 'Edit',   'badge': 'bg-warning text-dark', 'icon': '✏️'},
        'delete': {'label': 'Delete', 'badge': 'bg-danger',            'icon': '🗑'},
        'view':   {'label': 'View',   'badge': 'bg-info text-dark',    'icon': '👁'},
    }

    def build_group(ct, model_label):
        perms = []
        for action, meta in ACTION_META.items():
            codename = f'{action}_{ct.model}'
            perm = Permission.objects.filter(content_type=ct, codename=codename).first()
            if perm:
                perms.append({
                    'id':    perm.pk,
                    'label': f"{meta['icon']} {meta['label']} {model_label}",
                    'badge': meta['badge'],
                })
        return perms

    return {
        'user_perms': build_group(user_ct, 'User'),
        'role_perms': build_group(role_ct, 'Role'),
    }


# ── User CRUD ──────────────────────────────────────────────────────────────────

@login_required
def user_list(request):
    check_perm(request.user, 'view_customuser')
    users = CustomUser.objects.select_related('role').all()
    ctx = {'users': users}
    ctx.update(user_perms(request.user))
    return render(request, 'accounts/user_list.html', ctx)


@login_required
def user_create(request):
    check_perm(request.user, 'add_customuser')
    form = UserCreateForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'User created successfully.')
        return redirect('user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Create User'})


@login_required
def user_update(request, pk):
    check_perm(request.user, 'change_customuser')
    user = get_object_or_404(CustomUser, pk=pk)
    form = UserUpdateForm(request.POST or None, instance=user)
    if form.is_valid():
        form.save()
        messages.success(request, 'User updated.')
        return redirect('user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Edit User'})


@login_required
def user_delete(request, pk):
    check_perm(request.user, 'delete_customuser')
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'User deleted.')
        return redirect('user_list')
    return render(request, 'accounts/user_confirm_delete.html', {'user': user})


# ── Role CRUD ──────────────────────────────────────────────────────────────────

@login_required
def role_list(request):
    check_perm(request.user, 'view_role')
    roles = Role.objects.prefetch_related('permissions').all()
    ctx = {'roles': roles}
    ctx.update(user_perms(request.user))
    return render(request, 'accounts/role_list.html', ctx)


@login_required
def role_create(request):
    check_perm(request.user, 'add_role')
    form = RoleForm(request.POST or None)
    grouped = get_grouped_permissions()
    if form.is_valid():
        form.save()
        messages.success(request, 'Role created.')
        return redirect('role_list')
    return render(request, 'accounts/role_form.html', {
        'form': form,
        'title': 'Create Role',
        **grouped,
    })


@login_required
def role_update(request, pk):
    check_perm(request.user, 'change_role')
    role = get_object_or_404(Role, pk=pk)
    form = RoleForm(request.POST or None, instance=role)
    grouped = get_grouped_permissions()
    # IDs of already-assigned permissions so template can pre-check boxes
    selected_ids = set(role.permissions.values_list('pk', flat=True))
    if form.is_valid():
        form.save()
        messages.success(request, 'Role updated.')
        return redirect('role_list')
    return render(request, 'accounts/role_form.html', {
        'form': form,
        'title': 'Edit Role',
        'selected_ids': selected_ids,
        **grouped,
    })


@login_required
def role_delete(request, pk):
    check_perm(request.user, 'delete_role')
    role = get_object_or_404(Role, pk=pk)
    if request.method == 'POST':
        role.delete()
        messages.success(request, 'Role deleted.')
        return redirect('role_list')
    return render(request, 'accounts/role_delete.html', {'role': role})