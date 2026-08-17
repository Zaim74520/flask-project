from flask_migrate import Migrate
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

# Конфигурация
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "supersecretkey123")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Инициализация БД
db = SQLAlchemy(app)
migrate = Migrate(app, db)


# Модели
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)


# Настройка Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Маршруты
@app.route("/")
@login_required
def index():
    cards = Card.query.all()
    return render_template("index.html", cards=cards)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if User.query.filter_by(username=username).first():
            flash("Пользователь уже существует!", "error")
            return redirect(url_for("register"))

        try:
            hashed_password = generate_password_hash(password, method="pbkdf2:sha256")
            new_user = User(username=username, password_hash=hashed_password)
            db.session.add(new_user)
            db.session.commit()
            flash("Регистрация успешна!", "success")
            return redirect(url_for("login"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка при регистрации: {str(e)}", "error")
            return redirect(url_for("register"))

    return render_template("registration.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("index"))
        else:
            flash("Неверный логин или пароль", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Вы вышли из системы", "info")
    return redirect(url_for("login"))


@app.route("/create", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        title = request.form.get("title")
        subtitle = request.form.get("subtitle")
        text = request.form.get("text")

        # Проверка обязательных полей
        if not title or not subtitle or not text:
            flash("Все поля обязательны для заполнения!", "error")
            return render_template(
                "create.html", title=title, subtitle=subtitle, text=text
            )

        # Проверка длины полей
        if len(title) < 3 or len(title) > 100:
            flash("Заголовок должен быть от 3 до 100 символов", "error")
            return render_template(
                "create.html", title=title, subtitle=subtitle, text=text
            )

        if len(subtitle) < 3 or len(subtitle) > 100:
            flash("Подзаголовок должен быть от 3 до 100 символов", "error")
            return render_template(
                "create.html", title=title, subtitle=subtitle, text=text
            )

        if len(text) < 10 or len(text) > 1000:
            flash("Текст должен быть от 10 до 1000 символов", "error")
            return render_template(
                "create.html", title=title, subtitle=subtitle, text=text
            )

        try:
            new_card = Card(title=title, subtitle=subtitle, text=text)
            db.session.add(new_card)
            db.session.commit()
            flash("Карточка успешно создана!", "success")
            return redirect(url_for("index"))
        except Exception as e:
            db.session.rollback()
            flash(f"Произошла ошибка: {str(e)}", "error")
            return render_template(
                "create.html", title=title, subtitle=subtitle, text=text
            )
    return render_template("create.html")


if __name__ == "__main__":
    app.run(debug=True)
