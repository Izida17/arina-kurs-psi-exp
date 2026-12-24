"""
Definition of urls for DjangoWebProject1.
"""

from datetime import datetime
from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from app import forms, views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.home, name='home'),
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('login/',
         LoginView.as_view
         (
             template_name='app/login.html',
             authentication_form=forms.BootstrapAuthenticationForm,
             extra_context=
             {
                 'title': 'Вход',
                 'year' : datetime.now().year,
             }
         ),
         name='login'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('admin/', admin.site.urls),
    path('links/', views.links, name='links'),
    path('pool/', views.pool, name='pool'),
    path('registration/', views.registration, name='registration'),
    # Блог
    path('blog/', views.blog, name='blog'),
    path('blogpost/<int:parameter>/', views.blogpost, name='blogpost'),
    path('blogpost/<int:parameter>/edit/', views.editpost, name='editpost'),
    path('blogpost/<int:parameter>/delete/', views.deletepost, name='deletepost'),
    path('comment/<int:parameter>/edit/', views.comment_edit, name='comment_edit'),
    path('comment/<int:parameter>/delete/', views.comment_delete, name='comment_delete'),
    path('myposts/', views.myposts, name='myposts'),
    path('newpost/', views.newpost, name='newpost'),
    path('rules/', views.rules, name='rules'),
    path('video/', views.videopost, name='videopost'),
    # Каталог
    path('catalog/', views.catalog, name='catalog'),
    path('catalog/category/<int:parameter>/', views.catalog_category, name='catalog_category'),
    path('catalog/item/<int:parameter>/', views.catalog_item, name='catalog_item'),
    path('catalog/newcategory/', views.newcategory, name='newcategory'),
    path('catalog/newitem/', views.newitem, name='newitem'),
    # Новости
    path('news/', views.news_list, name='news'),
    path('news/<int:parameter>/', views.newspost, name='newspost'),
    # Заказы клиента
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:parameter>/', views.add_to_cart, name='add_to_cart'),
    path('orders/my/', views.my_orders, name='my_orders'),
    path('orders/my/<int:parameter>/', views.my_order, name='my_order'),
    # Заказы менеджера
    path('orders/', views.manager_orders, name='manager_orders'),
    path('orders/<int:parameter>/', views.manager_order, name='manager_order'),
    # Веб-интерфейс администратора
    path('manage/catalog/', views.manage_catalog, name='manage_catalog'),
    path('manage/category/add/', views.manage_category_edit, name='manage_category_add'),
    path('manage/category/<int:parameter>/edit/', views.manage_category_edit, name='manage_category_edit'),
    path('manage/category/<int:parameter>/delete/', views.manage_category_delete, name='manage_category_delete'),
    path('manage/item/add/', views.manage_item_edit, name='manage_item_add'),
    path('manage/item/<int:parameter>/edit/', views.manage_item_edit, name='manage_item_edit'),
    path('manage/item/<int:parameter>/delete/', views.manage_item_delete, name='manage_item_delete'),
    path('manage/news/', views.manage_news, name='manage_news'),
    path('manage/news/add/', views.manage_news_edit, name='manage_news_add'),
    path('manage/news/<int:parameter>/edit/', views.manage_news_edit, name='manage_news_edit'),
    path('manage/news/<int:parameter>/delete/', views.manage_news_delete, name='manage_news_delete'),
    path('manage/users/', views.manage_users, name='manage_users'),
    path('manage/users/manager/', views.manage_manager_add, name='manage_manager_add'),
    path('manage/users/<int:parameter>/delete/', views.manage_user_delete, name='manage_user_delete'),
    path('manage/rules/', views.manage_rules, name='manage_rules'),
    path('manage/messages/', views.manage_messages, name='manage_messages'),
    path('manage/messages/<int:parameter>/delete/', views.manage_message_delete, name='manage_message_delete'),
]

if settings.DEBUG:
        urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)