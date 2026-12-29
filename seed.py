from sqlalchemy.orm import Session

from app.auth import hash_password
from app.database import SessionLocal
from app.models import Activity, Collection, Place, Review, User

MOCK_PLACES = [
    dict(name="Кофейня «Зерно»", category="coffees", category_label="Кофейни",
         description="Уютная кофейня с обжаркой на месте и Wi-Fi для работы.",
         address="ул. Тверская, 12", lat=55.757, lng=37.613,
         gradient="linear-gradient(135deg,#c8b89a,#8a7a5a)", rating=4.8, reviews_count=2, views=300),
    dict(name="Кофе и точка", category="coffees", category_label="Кофейни",
         description="Спешелти-кофе навынос и свежая выпечка каждое утро.",
         address="ул. Арбат, 5", lat=55.751, lng=37.599,
         gradient="linear-gradient(135deg,#d4c4a8,#9a8a6a)", rating=4.6, reviews_count=0, views=280),
    dict(name="Ресторан «Пряности»", category="restaurants", category_label="Рестораны",
         description="Авторская кухня и сезонные блюда из локальных продуктов.",
         address="Пятницкая ул., 20", lat=55.739, lng=37.627,
         gradient="linear-gradient(135deg,#b5a58b,#6f5f4a)", rating=4.7, reviews_count=1, views=350),
    dict(name="Тратория «Соль»", category="restaurants", category_label="Рестораны",
         description="Итальянская паста ручной работы и винная карта.",
         address="Кутузовский пр-т, 8", lat=55.742, lng=37.545,
         gradient="linear-gradient(135deg,#c9a58b,#7a5a4a)", rating=4.5, reviews_count=0, views=250),
    dict(name="Парк «Липки»", category="parks", category_label="Парки",
         description="Тихий парк в центре: скамейки, пруд и летняя сцена.",
         address="ул. Знаменка, 1", lat=55.750, lng=37.610,
         gradient="linear-gradient(135deg,#a8b89a,#6a7a5a)", rating=4.9, reviews_count=0, views=400),
    dict(name="Сад «Эрмитаж»", category="parks", category_label="Парки",
         description="Исторический сад с фонтанами и тенистыми аллеями.",
         address="ул. Каретный Ряд, 3", lat=55.769, lng=37.610,
         gradient="linear-gradient(135deg,#b8c8a8,#7a8a6a)", rating=4.7, reviews_count=0, views=320),
    dict(name="Цветы «Флора»", category="flowers", category_label="Цветы",
         description="Букеты ручной сборки и комнатные растения.",
         address="ул. Маросейка, 9", lat=55.757, lng=37.640,
         gradient="linear-gradient(135deg,#d4b8c4,#9a7a8a)", rating=4.6, reviews_count=0, views=200),
    dict(name="Мастерская «Лепесток»", category="flowers", category_label="Цветы",
         description="Флористика на заказ и сухоцветы.",
         address="ул. Покровка, 15", lat=55.758, lng=37.646,
         gradient="linear-gradient(135deg,#e0c4cc,#a88a94)", rating=4.4, reviews_count=0, views=180),
    dict(name="Антикафе «Тихий час»", category="students", category_label="Места для студентов",
         description="Пространство для учёбы: розетки, тишина и безлимитный чай.",
         address="ул. Мясницкая, 24", lat=55.762, lng=37.636,
         gradient="linear-gradient(135deg,#b8c4d4,#7a8a9a)", rating=4.8, reviews_count=1, views=310),
    dict(name="Коворкинг «Парта»", category="students", category_label="Места для студентов",
         description="Недорогой коворкинг рядом с вузами.",
         address="ул. Профсоюзная, 10", lat=55.678, lng=37.563,
         gradient="linear-gradient(135deg,#c4d4e0,#8a9aaa)", rating=4.5, reviews_count=0, views=220),
    dict(name="Бар «Полночь»", category="bars", category_label="Бары",
         description="Коктейли, крафтовое пиво и живая музыка по пятницам.",
         address="ул. Никольская, 7", lat=55.756, lng=37.623,
         gradient="linear-gradient(135deg,#a89a8b,#5a4a3a)", rating=4.6, reviews_count=0, views=330),
    dict(name="Винный бар «Пробка»", category="bars", category_label="Бары",
         description="Небольшой бар с винной картой и закусками.",
         address="ул. Пятницкая, 40", lat=55.738, lng=37.629,
         gradient="linear-gradient(135deg,#b8a89a,#6a5a4a)", rating=4.7, reviews_count=0, views=310),
]

MOCK_COLLECTIONS = [
    dict(title="Кофейни для учёбы", description="Тихие места с Wi-Fi и розетками",
         gradient="linear-gradient(135deg,#c8b89a,#8a7a5a)", place_indices=[0, 1, 8, 9]),
    dict(title="Завтраки до 12:00", description="Лучшие утренние места города",
         gradient="linear-gradient(135deg,#d4c4a8,#9a8a6a)", place_indices=[0, 2, 3]),
    dict(title="Атмосферные бары", description="Для вечерних встреч с друзьями",
         gradient="linear-gradient(135deg,#a89a8b,#5a4a3a)", place_indices=[10, 11]),
    dict(title="Парки и скверы", description="Где гулять в выходные",
         gradient="linear-gradient(135deg,#a8b89a,#6a7a5a)", place_indices=[4, 5]),
    dict(title="Цветочные мастерские", description="Букеты и растения ручной работы",
         gradient="linear-gradient(135deg,#d4b8c4,#9a7a8a)", place_indices=[6, 7]),
]

MOCK_REVIEWS = [
    dict(place_index=0, author="Анна", text="Отличный кофе и очень уютно, удобно работать."),
    dict(place_index=0, author="Игорь", text="Wi-Fi быстрый, розетки есть — идеально для учёбы."),
    dict(place_index=2, author="Мария", text="Очень вкусные сезонные блюда, рекомендую."),
    dict(place_index=8, author="Студент", text="Тихо, можно готовиться к экзаменам."),
]

MOCK_ACTIVITIES = [
    ("05.04", "Новое заведение: «Кофе и точка»"),
    ("04.04", "Новый отзыв на «Кофейня «Зерно»»"),
    ("03.04", "Зарегистрирован новый пользователь"),
    ("02.04", "Подборка «Кофейни для учёбы» обновлена"),
]


def seed_database() -> None:
    db: Session = SessionLocal()
    try:
        if db.query(Place).count() > 0:
            return

        admin = User(
            name="Администратор",
            email="admin@lokali.ru",
            password_hash=hash_password("password123"),
            role="admin",
        )
        user = User(
            name="Демо-пользователь",
            email="user@lokali.ru",
            password_hash=hash_password("password123"),
            role="user",
        )
        db.add_all([admin, user])
        db.flush()

        places = []
        for data in MOCK_PLACES:
            p = Place(**data)
            db.add(p)
            places.append(p)
        db.flush()

        for cdata in MOCK_COLLECTIONS:
            indices = cdata["place_indices"]
            c = Collection(
                title=cdata["title"],
                description=cdata["description"],
                gradient=cdata["gradient"],
                is_official=True,
            )
            c.places = [places[i] for i in indices]
            db.add(c)

        for rdata in MOCK_REVIEWS:
            place = places[rdata["place_index"]]
            review = Review(
                place_id=place.id,
                author_name=rdata["author"],
                text=rdata["text"],
                status="approved",
            )
            db.add(review)

        for date_str, text in MOCK_ACTIVITIES:
            db.add(Activity(date_str=date_str, text=text))

        db.commit()
        print("[seed] База заполнена начальными данными.")
    finally:
        db.close()