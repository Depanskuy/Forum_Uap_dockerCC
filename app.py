import os

from flask import Flask

from config import Config
from extensions import db, login_manager


def seed_categories():
    from models import Category

    defaults = [
        ("Umum", "umum", "Diskusi bebas seputar apa saja."),
        ("Teknologi", "teknologi", "Pemrograman, cloud, dan teknologi."),
        ("Tugas & Kuliah", "tugas", "Tanya jawab tugas dan perkuliahan."),
        ("Off-Topic", "off-topic", "Obrolan santai di luar topik utama."),
    ]
    existing = {c.slug for c in Category.query.all()}
    for name, slug, desc in defaults:
        if slug not in existing:
            db.session.add(Category(name=name, slug=slug, description=desc))
    db.session.commit()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from auth import auth_bp
    from forum import forum_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(forum_bp)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    with app.app_context():
        import models  # noqa: F401

        db.create_all()
        seed_categories()

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False)
