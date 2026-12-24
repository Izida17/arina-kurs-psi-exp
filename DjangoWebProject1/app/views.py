
from datetime import datetime
from django.shortcuts import render, redirect
from django.http import HttpRequest
from .forms import FeedbackForm, ContactMessageForm, SiteRulesForm

from django.contrib.auth.models import User
from .forms import RegistrationForm

from .models import Blog

from .forms import CommentForm
from .models import Comment

from .forms import BlogForm
from .forms import CategoryForm, CatalogItemForm
from .models import Category, CatalogItem
from .models import News, Order, OrderItem, ContactMessage, SiteRules
from .forms import NewsForm, ManagerCreateForm, OrderStatusForm
from .roles import ensure_groups, is_client, is_manager, is_admin, can_buy, can_moderate, CLIENT_GROUP, MANAGER_GROUP
from django.contrib.auth.models import Group
from django.contrib import messages
from django.db.models import Q

def home(request):
    # Главная
    assert isinstance(request, HttpRequest)
    latest_news = News.objects.all()[:3]
    return render(
        request,
        'app/index.html',
        {
            'title':'Главная',
            'year':datetime.now().year,
            'latest_news': latest_news,
        }
    )

def contact(request):
    # Контакты и форма обратной связи
    assert isinstance(request, HttpRequest)
    if request.method == 'POST':
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            ContactMessage.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                text=form.cleaned_data['text'],
            )
            messages.success(request, 'Сообщение отправлено. Мы ответим на указанный e-mail.')
            return redirect('contact')
    else:
        form = ContactMessageForm()
    return render(
        request,
        'app/contact.html',
        {
            'title':'Контакты',
            'message':'Страница контактов',
            'form': form,
            'year':datetime.now().year,
        }
    )

def about(request):
    # О нас
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/about.html',
        {
            'title':'О нас',
            'message':'Your application description page.',
            'year':datetime.now().year,
        }
    )

def links(request):
    # Ресурсы
    return render(
        request,
        'app/links.html',
        {
            'title': 'Полезные ресурсы',
            'year': datetime.now().year,
        }
    )

def pool(request):
    # Отзывы
    if request.method == 'POST':                    
        form = FeedbackForm(request.POST)           
        if form.is_valid():                         
            data = form.cleaned_data                
            return render(request, 'app/pool.html', {
                'form': None,                       
                'data': data,                       
                'title': 'Спасибо за отзыв',
                'year': datetime.now().year,
            })
    else:
        form = FeedbackForm()                      
    
    return render(request, 'app/pool.html', {
        'form': form,                               
        'title': 'Обратная связь',
        'year': datetime.now().year,
    })

def registration(request):
    """Метод регистрации нового пользователя (лекция 8) практ 6"""
    if request.method == "POST":
        regform = RegistrationForm(request.POST)
        if regform.is_valid():
            reg_f = regform.save(commit=False)   # не сохраняем сразу
            reg_f.is_staff = False               # запрещаем вход в админку
            reg_f.is_active = True               # активируем пользователя
            reg_f.is_superuser = False           # не суперпользователь
            reg_f.date_joined = datetime.now()
            reg_f.last_login = datetime.now()
            reg_f.save()
            ensure_groups()
            reg_f.groups.add(Group.objects.get(name=CLIENT_GROUP))
            return redirect('home')              # после регистрации — на главную
    else:
        regform = RegistrationForm()

    return render(
        request,
        'app/registration.html',
        {
            'form': regform,
            'title': 'Регистрация',
            'year': datetime.now().year,
        }
    )

def blog(request):
    """Страница со списком всех статей блога (лента)"""
    posts = Blog.objects.all().order_by('-posted')   # Все статьи, отсортированные по дате (новые сверху)
    
    return render(
        request,
        'app/blog.html',
        {
            'title': 'Блог',
            'posts': posts,                     # Передаём список статей в шаблон
            'year': datetime.now().year,
        }
    )

def blogpost(request, parameter):
    """Страница одной статьи + добавление комментариев"""
    post_1 = Blog.objects.get(id=parameter)     # Получаем статью по id (parameter)
    comments = Comment.objects.filter(post=post_1)   # Все комментарии к этой статье
    
    if request.method == "POST" and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post_1
            comment.author = request.user          # Текущий авторизованный пользователь
            comment.save()
            return redirect('blogpost', parameter=post_1.id)  # Перезагрузка страницы
    else:
        form = CommentForm()
    
    return render(
        request,
        'app/blogpost.html',
        {
            'title': post_1.title,
            'post_1': post_1,                   # Передаём одну статью
            'comments': comments,
            'form': form,
            'year': datetime.now().year,
        }
    )

def newpost(request):
    """Новая статья. Доступна клиенту, а также менеджеру и администратору."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES)   # request.FILES обязателен для загрузки файлов!
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('blog')                    # Переадресация на список статей
    else:
        form = BlogForm()
    
    return render(request, 'app/newpost.html', {
        'form': form,
        'title': 'Добавить новую статью',
        'year': datetime.now().year,
    })


def myposts(request):
    """Свои статьи. Администратор видит все — это наполнение сайта."""
    if not request.user.is_authenticated:
        return redirect('login')
    if is_admin(request.user):
        posts = Blog.objects.all()
    else:
        posts = Blog.objects.filter(author=request.user)
    return render(request, 'app/myposts.html', {
        'title': 'Мои статьи',
        'posts': posts,
        'year': datetime.now().year,
    })


def editpost(request, parameter):
    """Правка статьи автором или администратором."""
    if not request.user.is_authenticated:
        return redirect('login')
    post = Blog.objects.get(id=parameter)
    if post.author_id != request.user.id and not is_admin(request.user):
        messages.error(request, 'Можно править только свою статью.')
        return redirect('blogpost', parameter=post.id)
    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blogpost', parameter=post.id)
    else:
        form = BlogForm(instance=post)
    return render(request, 'app/newpost.html', {
        'form': form,
        'title': 'Редактирование статьи',
        'year': datetime.now().year,
    })


def deletepost(request, parameter):
    if not request.user.is_authenticated:
        return redirect('login')
    post = Blog.objects.get(id=parameter)
    if post.author_id != request.user.id and not is_admin(request.user):
        messages.error(request, 'Можно удалить только свою статью.')
        return redirect('blogpost', parameter=post.id)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Статья удалена.')
        return redirect('myposts')
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить статью',
        'object_name': post.title,
        'year': datetime.now().year,
    })


def comment_edit(request, parameter):
    if not request.user.is_authenticated:
        return redirect('login')
    comment = Comment.objects.get(id=parameter)
    if comment.author_id != request.user.id:
        messages.error(request, 'Можно править только свой комментарий.')
        return redirect('blogpost', parameter=comment.post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('blogpost', parameter=comment.post_id)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'app/newpost.html', {
        'form': form,
        'title': 'Редактирование комментария',
        'year': datetime.now().year,
    })


def comment_delete(request, parameter):
    if not request.user.is_authenticated:
        return redirect('login')
    comment = Comment.objects.get(id=parameter)
    own = comment.author_id == request.user.id
    if not own and not can_moderate(request.user):
        messages.error(request, 'Нельзя удалить чужой комментарий.')
        return redirect('blogpost', parameter=comment.post_id)
    post_id = comment.post_id
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Комментарий удалён.')
        return redirect('blogpost', parameter=post_id)
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить комментарий',
        'object_name': comment.text[:80],
        'year': datetime.now().year,
    })

def videopost(request):
    """Страница с видео-контентом"""
    return render(request, 'app/videopost.html', {
        'title': 'Видео материалы',
        'year': datetime.now().year,
    })


def catalog(request):
    """Страница «Каталог»: список категорий"""
    categories = Category.objects.all()
    return render(
        request,
        'app/catalog.html',
        {
            'title': 'Каталог',
            'categories': categories,
            'year': datetime.now().year,
        }
    )


def catalog_category(request, parameter):
    """Список элементов выбранной категории. parameter — id категории"""
    category = Category.objects.get(id=parameter)
    items = CatalogItem.objects.filter(category=category)
    return render(
        request,
        'app/catalog_category.html',
        {
            'title': category.name,
            'category': category,
            'items': items,
            'year': datetime.now().year,
        }
    )


def catalog_item(request, parameter):
    """Подробное описание элемента каталога. parameter — id элемента"""
    item = CatalogItem.objects.get(id=parameter)
    return render(
        request,
        'app/catalog_item.html',
        {
            'title': item.name,
            'item': item,
            'year': datetime.now().year,
        }
    )


def newcategory(request):
    """Добавление новой категории каталога (только для администратора)"""
    if not request.user.is_superuser:
        return redirect('catalog')

    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('catalog')
    else:
        form = CategoryForm()

    return render(request, 'app/newcategory.html', {
        'form': form,
        'title': 'Добавить категорию',
        'year': datetime.now().year,
    })


def newitem(request):
    """Добавление нового элемента каталога (только для администратора)"""
    if not request.user.is_superuser:
        return redirect('catalog')

    if request.method == "POST":
        form = CatalogItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('catalog')
    else:
        form = CatalogItemForm()

    return render(request, 'app/newitem.html', {
        'form': form,
        'title': 'Добавить услугу',
        'year': datetime.now().year,
    })


def _year():
    return datetime.now().year


def news_list(request):
    """Все новости, новые сверху"""
    posts = News.objects.all()
    return render(request, 'app/news.html', {
        'title': 'Новости',
        'posts': posts,
        'year': _year(),
    })


def newspost(request, parameter):
    """Одна новость"""
    post = News.objects.get(id=parameter)
    return render(request, 'app/newspost.html', {
        'title': post.title,
        'post': post,
        'year': _year(),
    })


def get_cart(user):
    cart = Order.objects.filter(user=user, status=Order.STATUS_CART).first()
    if cart is None:
        cart = Order.objects.create(user=user, status=Order.STATUS_CART)
    return cart


def add_to_cart(request, parameter):
    """Добавить услугу в корзину. Только клиент."""
    if not can_buy(request.user):
        messages.error(request, 'Заказывать услуги может только клиент. Войдите или зарегистрируйтесь.')
        return redirect('home' if request.user.is_authenticated else 'login')
    if request.method != 'POST':
        return redirect('catalog_item', parameter=parameter)
    service = CatalogItem.objects.get(id=parameter)
    cart = get_cart(request.user)
    line = OrderItem.objects.filter(order=cart, service=service).first()
    if line:
        line.quantity += 1
        line.save()
    else:
        OrderItem.objects.create(order=cart, service=service, quantity=1, price=service.price)
    messages.success(request, 'Услуга добавлена в корзину.')
    return redirect('cart')


def cart(request):
    """Корзина текущего заказа. Только клиент."""
    if not can_buy(request.user):
        messages.error(request, 'Корзина доступна только клиенту.')
        return redirect('home' if request.user.is_authenticated else 'login')
    cart_order = get_cart(request.user)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'checkout':
            if not cart_order.items.exists():
                messages.error(request, 'Корзина пуста.')
                return redirect('cart')
            cart_order.comment = request.POST.get('comment', '')
            cart_order.status = Order.STATUS_NEW
            cart_order.created = datetime.now()
            cart_order.save()
            messages.success(request, 'Заказ оформлен.')
            return redirect('my_orders')
        line = OrderItem.objects.get(id=request.POST.get('item_id'), order=cart_order)
        if action == 'remove':
            line.delete()
        elif action == 'update':
            try:
                qty = int(request.POST.get('quantity') or 1)
            except ValueError:
                qty = 1
            if qty < 1:
                line.delete()
            else:
                line.quantity = qty
                line.save()
        return redirect('cart')
    return render(request, 'app/cart.html', {
        'title': 'Корзина',
        'cart': cart_order,
        'year': _year(),
    })


def my_orders(request):
    if not can_buy(request.user):
        messages.error(request, 'История заказов доступна только клиенту.')
        return redirect('home' if request.user.is_authenticated else 'login')
    orders = Order.objects.filter(user=request.user).exclude(status=Order.STATUS_CART)
    return render(request, 'app/my_orders.html', {
        'title': 'Мои заказы',
        'orders': orders,
        'year': _year(),
    })


def my_order(request, parameter):
    """Просмотр, правка и удаление своего заказа, пока он новый."""
    if not can_buy(request.user):
        messages.error(request, 'История заказов доступна только клиенту.')
        return redirect('home' if request.user.is_authenticated else 'login')
    order = Order.objects.get(id=parameter, user=request.user)
    if order.status == Order.STATUS_CART:
        return redirect('cart')
    if request.method == 'POST':
        if order.status != Order.STATUS_NEW:
            messages.error(request, 'Этот заказ уже обрабатывается, изменить его нельзя.')
            return redirect('my_order', parameter=order.id)
        action = request.POST.get('action')
        if action == 'delete':
            order.delete()
            messages.success(request, 'Заказ удалён.')
            return redirect('my_orders')
        if action == 'remove':
            OrderItem.objects.get(id=request.POST.get('item_id'), order=order).delete()
            if not order.items.exists():
                order.delete()
                return redirect('my_orders')
        if action == 'update':
            line = OrderItem.objects.get(id=request.POST.get('item_id'), order=order)
            try:
                qty = int(request.POST.get('quantity') or 1)
            except ValueError:
                qty = 1
            if qty < 1:
                line.delete()
            else:
                line.quantity = qty
                line.save()
        if action == 'comment':
            order.comment = request.POST.get('comment', '')
            order.save()
        return redirect('my_order', parameter=order.id)
    return render(request, 'app/my_order.html', {
        'title': f'Заказ №{order.id}',
        'order': order,
        'year': _year(),
    })


def manager_orders(request):
    if not can_moderate(request.user):
        messages.error(request, 'Раздел заказов доступен только менеджеру.')
        return redirect('home' if request.user.is_authenticated else 'login')
    orders = Order.objects.exclude(status=Order.STATUS_CART)
    return render(request, 'app/manager_orders.html', {
        'title': 'Заказы',
        'orders': orders,
        'year': _year(),
    })


def manager_order(request, parameter):
    if not can_moderate(request.user):
        messages.error(request, 'Раздел заказов доступен только менеджеру.')
        return redirect('home' if request.user.is_authenticated else 'login')
    order = Order.objects.get(id=parameter)
    if order.status == Order.STATUS_CART:
        return redirect('manager_orders')
    if request.method == 'POST':
        form = OrderStatusForm(request.POST)
        if form.is_valid():
            order.status = form.cleaned_data['status']
            order.comment = form.cleaned_data['comment']
            order.save()
            messages.success(request, 'Статус заказа обновлён.')
            return redirect('manager_orders')
    else:
        form = OrderStatusForm(initial={'status': order.status, 'comment': order.comment})
    return render(request, 'app/manager_order.html', {
        'title': f'Заказ №{order.id}',
        'order': order,
        'form': form,
        'year': _year(),
    })


def _admin_only(request):
    if is_admin(request.user):
        return None
    if request.user.is_authenticated:
        messages.error(request, 'Раздел доступен только администратору.')
        return redirect('home')
    return redirect('login')


def manage_catalog(request):
    denied = _admin_only(request)
    if denied:
        return denied
    return render(request, 'app/manage_catalog.html', {
        'title': 'Управление каталогом',
        'categories': Category.objects.all(),
        'items': CatalogItem.objects.select_related('category'),
        'year': _year(),
    })


def manage_category_edit(request, parameter=None):
    denied = _admin_only(request)
    if denied:
        return denied
    category = Category.objects.get(id=parameter) if parameter else None
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('manage_catalog')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'app/manage_form.html', {
        'title': 'Категория каталога',
        'form': form,
        'year': _year(),
        'back': 'manage_catalog',
    })


def manage_category_delete(request, parameter):
    denied = _admin_only(request)
    if denied:
        return denied
    category = Category.objects.get(id=parameter)
    if request.method == 'POST':
        category.delete()
        return redirect('manage_catalog')
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить категорию',
        'object_name': category.name,
        'year': _year(),
    })


def manage_item_edit(request, parameter=None):
    denied = _admin_only(request)
    if denied:
        return denied
    item = CatalogItem.objects.get(id=parameter) if parameter else None
    if request.method == 'POST':
        form = CatalogItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            return redirect('manage_catalog')
    else:
        form = CatalogItemForm(instance=item)
    return render(request, 'app/manage_form.html', {
        'title': 'Услуга каталога',
        'form': form,
        'multipart': True,
        'year': _year(),
        'back': 'manage_catalog',
    })


def manage_item_delete(request, parameter):
    denied = _admin_only(request)
    if denied:
        return denied
    item = CatalogItem.objects.get(id=parameter)
    if request.method == 'POST':
        item.delete()
        return redirect('manage_catalog')
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить услугу',
        'object_name': item.name,
        'year': _year(),
    })


def manage_news(request):
    denied = _admin_only(request)
    if denied:
        return denied
    return render(request, 'app/manage_news.html', {
        'title': 'Управление новостями',
        'posts': News.objects.all(),
        'year': _year(),
    })


def manage_news_edit(request, parameter=None):
    denied = _admin_only(request)
    if denied:
        return denied
    post = News.objects.get(id=parameter) if parameter else None
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('manage_news')
    else:
        form = NewsForm(instance=post)
    return render(request, 'app/manage_form.html', {
        'title': 'Новость',
        'form': form,
        'multipart': True,
        'year': _year(),
        'back': 'manage_news',
    })


def manage_news_delete(request, parameter):
    denied = _admin_only(request)
    if denied:
        return denied
    post = News.objects.get(id=parameter)
    if request.method == 'POST':
        post.delete()
        return redirect('manage_news')
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить новость',
        'object_name': post.title,
        'year': _year(),
    })


def manage_users(request):
    denied = _admin_only(request)
    if denied:
        return denied
    ensure_groups()
    query = (request.GET.get('q') or '').strip()
    clients = User.objects.filter(is_superuser=False).exclude(groups__name=MANAGER_GROUP).order_by('username')
    managers = User.objects.filter(groups__name=MANAGER_GROUP).order_by('username')
    if query:
        clients = clients.filter(Q(username__icontains=query) | Q(email__icontains=query))
        managers = managers.filter(Q(username__icontains=query) | Q(email__icontains=query))
    return render(request, 'app/manage_users.html', {
        'title': 'Пользователи',
        'clients': clients,
        'managers': managers,
        'query': query,
        'year': _year(),
    })


def manage_manager_add(request):
    denied = _admin_only(request)
    if denied:
        return denied
    if request.method == 'POST':
        form = ManagerCreateForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_staff = False
            user.is_superuser = False
            user.is_active = True
            user.date_joined = datetime.now()
            user.save()
            ensure_groups()
            user.groups.add(Group.objects.get(name=MANAGER_GROUP))
            messages.success(request, 'Менеджер зарегистрирован.')
            return redirect('manage_users')
    else:
        form = ManagerCreateForm()
    return render(request, 'app/manage_form.html', {
        'title': 'Регистрация менеджера',
        'form': form,
        'year': _year(),
        'back': 'manage_users',
    })


def manage_user_delete(request, parameter):
    denied = _admin_only(request)
    if denied:
        return denied
    person = User.objects.get(id=parameter)
    if person.is_superuser or person == request.user:
        messages.error(request, 'Администратора удалить нельзя.')
        return redirect('manage_users')
    if request.method == 'POST':
        person.delete()
        messages.success(request, 'Пользователь удалён.')
        return redirect('manage_users')
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить пользователя',
        'object_name': person.username,
        'year': _year(),
    })


DEFAULT_RULES = (
    "На сайте общаемся уважительно. Оскорбления и реклама удаляются.\n"
    "Центр работает со взрослыми от 18 лет. Не берём детей, подростков, зависимости и психиатрические диагнозы.\n"
    "Сайт не оказывает экстренную помощь. Если есть угроза жизни, звоните 112."
)


def get_rules():
    rules, _created = SiteRules.objects.get_or_create(pk=1, defaults={"text": DEFAULT_RULES})
    return rules


def rules(request):
    return render(request, 'app/rules.html', {
        'title': 'Правила сайта',
        'rules': get_rules(),
        'year': _year(),
    })


def manage_rules(request):
    denied = _admin_only(request)
    if denied:
        return denied
    rules_obj = get_rules()
    if request.method == 'POST':
        form = SiteRulesForm(request.POST, instance=rules_obj)
        if form.is_valid():
            saved = form.save(commit=False)
            saved.updated = datetime.now()
            saved.save()
            messages.success(request, 'Правила обновлены.')
            return redirect('rules')
    else:
        form = SiteRulesForm(instance=rules_obj)
    return render(request, 'app/manage_form.html', {
        'title': 'Правила сайта',
        'form': form,
        'year': _year(),
        'back': 'rules',
    })


def manage_messages(request):
    if not can_moderate(request.user):
        messages.error(request, 'Обращения видит менеджер.')
        return redirect('home' if request.user.is_authenticated else 'login')
    return render(request, 'app/manage_messages.html', {
        'title': 'Обращения',
        'items': ContactMessage.objects.all(),
        'year': _year(),
    })


def manage_message_delete(request, parameter):
    if not can_moderate(request.user):
        return redirect('home')
    item = ContactMessage.objects.get(id=parameter)
    if request.method == 'POST':
        item.delete()
        return redirect('manage_messages')
    return render(request, 'app/manage_delete.html', {
        'title': 'Удалить обращение',
        'object_name': item.name,
        'year': _year(),
    })