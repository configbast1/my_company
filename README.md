# Django: Моя компанія (ТехноСвіт)

Сайт компанії з 5 розділами, до кожного з яких додано підрозділи.

## Що зроблено

- **5 розділів** (додаток `main`): Про компанію, Послуги, Проєкти, Команда, Контакти.
- **Підрозділи** винесені в **окремий додаток `subsections`** - по 3 підрозділи в кожному розділі (15 сторінок).
- Усі контролери - **на класах** (class-based views, `TemplateView`):
  - `main.views.HomeView` - головна сторінка;
  - `main.views.SectionView` - сторінка розділу зі списком його підрозділів;
  - `subsections.views.SubsectionView` - сторінка підрозділу з боковим меню.
- Випадне меню з підрозділами в шапці (context processor `main.context_processors.menu`).
- Хлібні крихти: Головна / Розділ / Підрозділ.
- Неіснуючий розділ або підрозділ повертає 404.

| Розділ | Підрозділи |
|---|---|
| Про компанію `/about/` | Історія, Місія та цінності, Нагороди |
| Послуги `/services/` | Веб-розробка, Мобільні застосунки, Хмарні рішення |
| Проєкти `/projects/` | Портфоліо, Кейси, Відгуки клієнтів |
| Команда `/team/` | Керівництво, Розробники, Вакансії |
| Контакти `/contacts/` | Офіси, Зворотний зв'язок, Як дістатися |

## Власна адмінка `/panel/`

Кастомна адмінка для всіх 5 моделей (`Department`, `Employee`, `Service`, `Client`, `Project`) на одній сторінці:

- вкладки для кожної таблиці + картки зі статистикою (кількість записів);
- форма додавання, таблиця з пошуком, редагування в модальному вікні (Esc / клік по фону закриває), видалення з підтвердженням;
- у підтвердженні видалення - попередження про зв'язки: видалення клієнта видаляє його проєкти (`CASCADE`), співробітники видаленого відділу лишаються без відділу (`SET_NULL`);
- зв'язки: `ForeignKey` - випадний список, `ManyToMany` (послуги проєкту) - чекбокси;
- валідація через `ModelForm` (`main/forms.py`): помилки (наприклад, email, що вже існує) показуються повідомленням, а не 500;
- доступ лише для користувачів зі статусом staff (`StaffRequiredMixin`), інших перенаправляє на вхід;
- контролер на класі: `main.panel.AdminPanelView` (один view обробляє дії `create_*`, `update_*`, `delete_*`);
- початкові дані - міграція `main/migrations/0002_seed_data.py`;
- моделі також зареєстровані у стандартній адмінці Django `/admin/` (`main/admin.py`);
- тести: `main/tests_panel.py`.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Відкрити http://127.0.0.1:8000/panel/

## Структура

```
config/                     # налаштування та головні urls.py
main/                       # головна + 5 розділів + власна адмінка
├── data.py                 # дані розділів
├── views.py                # HomeView, SectionView
├── panel.py                # AdminPanelView - власна адмінка
├── forms.py                # ModelForm для 5 моделей
├── admin.py                # реєстрація моделей у Django admin
├── urls.py
├── context_processors.py   # меню
├── templates/main/         # base.html, home.html, section.html
├── static/main/style.css
└── tests.py
subsections/                # окремий додаток для підрозділів
├── data.py                 # дані підрозділів
├── views.py                # SubsectionView
├── urls.py                 # /<розділ>/<підрозділ>/
└── templates/subsections/subsection.html
manage.py
```

## Запуск

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Відкрити http://127.0.0.1:8000/

Тести: `python manage.py test`

## Скріншоти

### Головна сторінка
![Головна](screenshots/01_home.png)

### Випадне меню з підрозділами
![Меню](screenshots/02_menu_subsections.png)

### Розділ «Послуги» зі списком підрозділів
![Розділ Послуги](screenshots/03_section_services.png)

### Підрозділ «Веб-розробка»
![Веб-розробка](screenshots/04_subsection_web.png)

### Підрозділ «Історія»
![Історія](screenshots/05_subsection_history.png)

### Розділ «Команда»
![Команда](screenshots/06_section_team.png)

## Скріншоти: власна адмінка

### Вкладка «Відділи» (після додавання запису)
![Адмінка: відділи](screenshots/07_admin_panel.png)

### Вкладка «Проєкти» (ForeignKey + ManyToMany)
![Адмінка: проєкти](screenshots/08_admin_panel_projects.png)

### Редагування в модальному вікні
![Редагування](screenshots/09_admin_panel_edit_modal.png)

### Вкладка «Клієнти»
![Адмінка: клієнти](screenshots/10_admin_panel_clients.png)

### Стандартна адмінка Django: проєкти
![Django admin](screenshots/11_django_admin_projects.png)

### Таблиці БД
![Таблиці БД](screenshots/12_db_tables.png)

## React-клієнт (окремий проєкт у папці `client/`)

React + Vite. Отримує дані з Django через JSON API (`/api/...`) і надсилає скаргу POST-запитом.
Інструкція запуску: [client/README.md](client/README.md).

### Послуги (`GET /api/services/`)
![React: послуги](screenshots/18_react_services.jpg)

### Команда (`GET /api/employees/`)
![React: команда](screenshots/19_react_team.jpg)

### Проєкти (`GET /api/projects/`)
![React: проєкти](screenshots/20_react_projects.jpg)

### Скарга (`POST /api/complaints/`)
![React: скарга](screenshots/21_react_complaint_post.jpg)


## Пагінація: каталог послуг `/catalog/`

Посторінкове виведення послуг (модель `Service`) - **по 25 елементів на сторінку**
(`SERVICES_PER_PAGE = 25` у `main/views.py`).

Приклад для 112 послуг: **5 сторінок = 25 + 25 + 25 + 25 + 12**.

- контролер на класі `main.views.ServiceListView` (`ListView` з `paginate_by = 25`);
- сортування `title, pk` - порядок стабільний, записи не дублюються і не губляться між сторінками;
- шаблон `main/templates/main/service_list.html`: таблиця, лічильник «Сторінка 2 з 5, показано 26-50»,
  пагінатор «« ‹ Назад 1 2 3 4 5 Далі › »» з підсвіченою поточною сторінкою
  (для великої кількості сторінок зайві згортаються в «…»);
- посилання «Каталог» у шапці сайту;
- неіснуюча сторінка (`?page=6`, `?page=abc`) повертає 404;
- команда `python manage.py seed_services` доводить кількість послуг у БД до 112
  (`--total N` - інша кількість). У `db.sqlite3` з репозиторію вже є 112 послуг;
- тести: `main/tests_pagination.py` (розміри сторінок 25-25-25-25-12, відсутність дублів, 404, команда).

Запуск:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_services      # якщо в БД менше 112 послуг
python manage.py runserver
# відкрити http://127.0.0.1:8000/catalog/
python manage.py test main.tests_pagination
```

Скріншоти:

| Сторінка 1 (1-25) | Сторінка 2 (26-50) | Сторінка 5 (101-112, 12 шт.) |
|---|---|---|
| ![1](screenshots/pagination-page-1.png) | ![2](screenshots/pagination-page-2.png) | ![5](screenshots/pagination-page-5.png) |

## REST API на Django REST Framework: `/api/v1/`

Додано `djangorestframework`. Контролери - **ViewSet-и** (`api/viewsets.py`), перетворення моделей у JSON і валідація -
**серіалізатори** (`api/serializers.py`), права доступу - `api/permissions.py`, маршрути - `DefaultRouter` у `api/urls.py`.
Попередні прості view `/api/company/`, `/api/services/` тощо (для React-клієнта) залишилися без змін.

### Іменування ендпоінтів

`/api/v1/<ресурс у множині>/[<id>/[<дія>/]]`: версія в URL, іменники в множині, без дієслів у шляху,
дія визначається HTTP-методом, вкладені колекції - через `/<id>/<колекція>/`.

| Метод і URL | Що робить | Доступ |
|---|---|---|
| `GET /api/v1/` | корінь API зі списком ресурсів | всі |
| `GET /api/v1/company/` | дані про компанію та 5 розділів | всі |
| `GET /api/v1/departments/` | відділи (+ `employees_count`) | всі |
| `GET /api/v1/departments/{id}/employees/` | співробітники відділу | всі |
| `GET /api/v1/employees/?department={id}` | співробітники | всі |
| `GET /api/v1/services/?is_active=true&search=веб&ordering=-price_from` | послуги | всі |
| `GET /api/v1/services/{id}/projects/` | проєкти, де використана послуга | всі |
| `GET /api/v1/clients/` | клієнти (+ `projects_count`) | всі |
| `GET /api/v1/clients/{id}/projects/` | проєкти клієнта | всі |
| `GET /api/v1/projects/?status=in_progress&client={id}` | проєкти (з назвою клієнта і послуг) | всі |
| `POST /api/v1/complaints/` | подати скаргу (JSON, ті самі правила, що у веб-формі) | всі |
| `GET /api/v1/complaints/` | список скарг | лише staff |
| `POST/PUT/PATCH/DELETE` на `departments`, `employees`, `services`, `clients`, `projects` | створення, зміна, видалення | лише staff |

Усі колекції - з **пагінацією** (`count`, `next`, `previous`, `results`): 25 на сторінку, `?page=2`, `?page_size=10` (до 100).
Пошук `?search=`, сортування `?ordering=`. Неіснуючий запис - 404, помилки валідації - 400 з описом по полях.

### Browsable API

Відкрийте `http://127.0.0.1:8000/api/v1/` у браузері: DRF покаже зручну HTML-сторінку (форми, фільтри, кнопка Log in -
`/api-auth/login/`). Чистий JSON: додати `?format=json` або заголовок `Accept: application/json`.

```bash
pip install -r requirements.txt
python manage.py runserver
curl http://127.0.0.1:8000/api/v1/services/?page_size=3
python manage.py test api.tests_v1
```

### Скріншоти

Browsable API:

| Корінь API | Послуги, сторінка 2 |
|---|---|
| ![root](screenshots/api-01-root-browsable.png) | ![services](screenshots/api-02-services-browsable.png) |

| Проєкти | Співробітники відділу |
|---|---|
| ![projects](screenshots/api-03-projects-browsable.png) | ![employees](screenshots/api-05-employees-by-department.png) |

Відповіді сервера (чистий JSON):

![project json](screenshots/api-04-project-detail-json.png)
![services json](screenshots/api-06-services-json-page.png)

## Адмінка Django `/admin/` і фото послуг

Стандартна адмінка Django налаштована для сайту «Моя Компанія». До **послуги** можна прикріпити **фото**
(поле `Service.image`, `ImageField`, міграція `0004_service_image`; потрібна бібліотека Pillow).

- Адмінка: `http://127.0.0.1:8000/admin/` (свій обліковий запис: `python manage.py createsuperuser`).
- Усі моделі зареєстровані: відділи, співробітники, послуги, клієнти, проєкти, скарги.
- **Послуги**: у списку - мініатюра фото, пошук, фільтр «Активна»; на формі - поле завантаження файлу, кнопка «Очистити»
  і попередній перегляд. Файл, який не є зображенням, адмінка відхиляє.
- Завантажені файли зберігаються в `media/services/` (`MEDIA_ROOT`), віддаються за `/media/...` (у режимі `DEBUG`).
- Фото видно: у **каталозі** `/catalog/` (колонка «Фото») і в **REST API** (`"image": "http://.../media/services/x.jpg"`, або `null`).
- У репозиторії для прикладу є 4 фото-заглушки (згенеровані зображення з назвою послуги), їх можна замінити
  своїми через адмінку.
- Тести: `main/tests_images.py` (форма має поле файлу, завантаження через адмінку, відхилення не-зображення,
  фото в списку адмінки, каталозі та API).

| Вхід в адмінку - список послуг з мініатюрами | Додавання послуги з фото |
|---|---|
| ![list](screenshots/admin-02-services-list-thumbnails.png) | ![add](screenshots/admin-03-add-service-with-photo.png) |

| Збережено, фото й попередній перегляд | Каталог із фото |
|---|---|
| ![saved](screenshots/admin-04-saved-with-preview.png) | ![catalog](screenshots/admin-05-catalog-with-photos.png) |

Головна сторінка адмінки та відповідь API з посиланням на фото:

![index](screenshots/admin-01-index.png)
![api](screenshots/admin-06-api-image-url.png)