from django.contrib.auth.models import Group

CLIENT_GROUP = "Клиент"
MANAGER_GROUP = "Менеджер"


def ensure_groups():
    Group.objects.get_or_create(name=CLIENT_GROUP)
    Group.objects.get_or_create(name=MANAGER_GROUP)


def is_manager(user):
    return user.is_authenticated and user.groups.filter(name=MANAGER_GROUP).exists()


def is_admin(user):
    return user.is_authenticated and user.is_superuser


def is_client(user):
    return user.is_authenticated and not is_admin(user) and not is_manager(user)


def can_buy(user):
    """Своя корзина и свои заказы только у клиента."""
    return is_client(user)


def can_moderate(user):
    return is_manager(user) or is_admin(user)


def roles_context(request):
    user = request.user
    manager = is_manager(user)
    admin = is_admin(user)
    return {
        "is_client": user.is_authenticated and not admin and not manager,
        "is_manager": manager,
        "is_admin": admin,
        "can_buy": user.is_authenticated and not admin and not manager,
        "can_moderate": manager or admin,
    }
