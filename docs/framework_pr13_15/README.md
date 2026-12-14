# Практические работы 13–15 · Консультант

РТУ МИРЭА · Алиев Никита · ЭФБО-01-24 · вариант 1

После настройки проекта по корневому README из корня репозитория выполните в активном окружении Python 3.12

```powershell
python -m pip install -r requirements-web.txt -r requirements-dev.txt
python webapp/manage.py migrate
python webapp/manage.py collectstatic --noinput
python webapp/manage.py check
python webapp/manage.py makemigrations --check --dry-run
python webapp/manage.py test schedule
python -m pytest webapp/schedule/checks/test_forms.py -v
python -m pytest webapp/schedule/checks/test_accounts.py::test_reset -v
python -m pytest -v
python webapp/manage.py runserver
```

- [ПР13](report_pr13.pdf) — главная /, журнал /bookings/, карточка, создание и изменение. Страницы содержат до 10 встреч. Фильтры сохраняются в ссылках перехода.
- [ПР14](report_pr14.pdf) — /accounts/signup/, /accounts/login/, /accounts/profile/, /accounts/password_change/ и /accounts/password_reset/. Письма в учебной конфигурации сохраняются в sent_emails в корне. Для сброса нужен адрес из профиля. Выход выполняется POST. Права группы на просмотр записей действуют в админке для сотрудников. В журнале студент видит свои записи, преподаватель — встречи на своих консультациях.
- [ПР15](report_pr15.pdf) — pytest.ini собирает консольные тесты tests, Django TestCase и проверки webapp/schedule/checks. Для проверок используется отдельная тестовая база SQLite.

Код проверяется на демонстрационных данных. В Git не добавляются письма, базы данных и локальные пароли.
