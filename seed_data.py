from database import engine, SessionLocal, Base
import models
from security import hash_password

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if already seeded
    if db.query(models.Category).first():
        print("База уже заполнена!")
        db.close()
        return

    print("Базаны маалыматтар менен толтуруу жүрүп жатат...")

    # 1. Categories
    cat_a = models.Category(category_name="Категория А (Мотоциклдер)")
    cat_b = models.Category(category_name="Категория В (Жеңил унаалар)")
    cat_c = models.Category(category_name="Категория С (Жүк ташуучу унаалар)")
    db.add_all([cat_a, cat_b, cat_c])
    db.commit()

    # 2. Questions & Answer Options
    questions_data = [
        {
            "text": "Калктуу конуштарда жеңил автоунаалардын максималдуу уруксат берилген ылдамдыгы канча?",
            "category_id": cat_b.id,
            "difficulty": "easy",
            "explanation": "ПДД боюнча калктуу пункттарда бардык транспорт каражаттарына 60 км/сааттан ашпаган ылдамдыкта жүрүүгө уруксат берилет.",
            "options": [
                ("50 км/саат", False),
                ("60 км/саат", True),
                ("70 км/саат", False),
                ("80 км/саат", False),
            ]
        },
        {
            "text": "«STOP» (2.5) белгиси эмнени талап кылат?",
            "category_id": cat_b.id,
            "difficulty": "easy",
            "explanation": "Знак 2.5 «Движение без остановки запрещено» требует обязательной остановки перед стоп-линией или краем проезжей части.",
            "options": [
                ("Ылдамдыкты азайтып өтүүнү", False),
                ("Токтобостон жүрүүгө тыюу салынат (милдеттүү токтоо)", True),
                ("Оңго гана бурулууну", False),
            ]
        },
        {
            "text": "Башкы жолдо келе жаткан айдоочу кандай артыкчылыкка ээ?",
            "category_id": cat_b.id,
            "difficulty": "easy",
            "explanation": "Башкы жолдогу транспорт жөнгө салынбаган кесилиштерден биринчи өтүү укугуна ээ.",
            "options": [
                ("Биринчи өтүү укугуна ээ", True),
                ("Баарына жол берүүгө милдеттүү", False),
                ("Оң жактан келгенге гана жол берет", False),
            ]
        },
        {
            "text": "Светофордун сары өчүп-күйүп турган белгиси эмнени билдирет?",
            "category_id": cat_b.id,
            "difficulty": "medium",
            "explanation": "Жылтылдаган сары белги жөнгө салынбаган кесилишти же жөө адамдар өтмөгүн билдирет, этияттык менен өтүү керек.",
            "options": [
                ("Кыймылга тыюу салынат", False),
                ("Жөнгө салынбаган кесилиш, этияттык талап кылынат", True),
                ("Жол бошогонун күтүү керек", False),
            ]
        },
        {
            "text": "Транспорт каражатын алкоголдук мас абалында башкарууга болобу?",
            "category_id": cat_b.id,
            "difficulty": "easy",
            "explanation": "Алкоголдук же баңгизаттык мас абалында унаа башкарууга катуу тыюу салынат жана мыйзам менен жазаланат.",
            "options": [
                ("Катуу тыюу салынат", True),
                ("Жакын аралыкка гана уруксат", False),
                ("Күндүз гана уруксат", False),
            ]
        }
    ]

    for q_data in questions_data:
        question = models.Question(
            text=q_data["text"],
            category_id=q_data["category_id"],
            difficulty=q_data["difficulty"],
            explanation=q_data["explanation"]
        )
        db.add(question)
        db.commit()
        db.refresh(question)

        for opt_text, is_corr in q_data["options"]:
            option = models.AnswerOption(
                question_id=question.id,
                text=opt_text,
                is_correct=is_corr
            )
            db.add(option)
        db.commit()

    # 3. Test Videos
    videos = [
        models.Video(
            title="Жол белгилери боюнча толук видеосабак",
            description="Тыюу салуучу, эскертүүчү жана артыкчылык белгилерин толук талдоо.",
            url="https://youtube.com/watch?v=pdd_signs_kg"
        ),
        models.Video(
            title="Кесилиштерден өтүү эрежелери (Перекрестки)",
            description="Жөнгө салынган жана салынбаган кесилиштер боюнча практикалык сабак.",
            url="https://youtube.com/watch?v=crossroads_pdd"
        )
    ]
    db.add_all(videos)

    # 4. Test User
    admin = models.User(
        email="admin@pdd.kg",
        username="admin",
        hashed_password=hash_password("admin123"),
        role="admin"
    )
    user = models.User(
        email="asan@mail.com",
        username="asan01",
        hashed_password=hash_password("asan00"),
        role="user"
    )
    db.add_all([admin, user])
    db.commit()

    print("База ийгиликтүү толтурулду! (Users, Categories, Questions, Videos)")
    db.close()

if __name__ == "__main__":
    seed()
