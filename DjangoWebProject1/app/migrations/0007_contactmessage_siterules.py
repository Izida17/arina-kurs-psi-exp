import datetime
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0006_news_order_orderitem'),
    ]

    operations = [
        migrations.CreateModel(
            name='ContactMessage',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=80, verbose_name='Имя')),
                ('email', models.EmailField(max_length=254, verbose_name='E-mail')),
                ('text', models.TextField(verbose_name='Сообщение')),
                ('created', models.DateTimeField(default=datetime.datetime.now, verbose_name='Создано')),
            ],
            options={
                'verbose_name': 'Обращение',
                'verbose_name_plural': 'Обращения',
                'ordering': ['-created'],
            },
        ),
        migrations.CreateModel(
            name='SiteRules',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('text', models.TextField(verbose_name='Текст правил')),
                ('updated', models.DateTimeField(default=datetime.datetime.now, verbose_name='Обновлены')),
            ],
            options={
                'verbose_name': 'Правила сайта',
                'verbose_name_plural': 'Правила сайта',
            },
        ),
    ]
