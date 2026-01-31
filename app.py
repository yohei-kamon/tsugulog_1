from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Post, Like, Follow
from forms import RegisterForm, LoginForm
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import os
from video_processor import analyze_videos
from flask_executor import Executor  # 追加

app = Flask(__name__)
app.config["SECRET_KEY"] = "tsugulog-secret-123"
app.config["UPLOAD_FOLDER"] = "static/uploads"

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.get_or_none(User.id == int(user_id))


def process_image(file, filename):
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    img = Image.open(file)
    img = img.convert("RGB")
    img.thumbnail((800, 800))
    img.save(path, "JPEG", quality=85)
    return filename


@app.route("/")
@login_required
def index():
    posts = Post.select().order_by(Post.created_at.desc())
    return render_template("index.html", posts=posts)


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        if User.get_or_none(User.username == form.username.data):
            flash("そのユーザー名は既に使用されています。")
        else:
            User.create(username=form.username.data, email=form.email.data, password=hashed_pw)
            flash("登録完了！ログインしてください。")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.get_or_none(User.username == form.username.data)
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("index"))
        flash("ログインに失敗しました。")
    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/post/create", methods=["GET", "POST"])
@login_required
def create_post():
    if request.method == "POST":
        caption = request.form.get("caption")
        file1 = request.files.get("file1")
        file2 = request.files.get("file2")
        if file1:
            fname1 = secure_filename(file1.filename)
            ext = fname1.split(".")[-1].lower()
            if ext in ["jpg", "jpeg", "png"]:
                saved_name1 = process_image(file1, f"img_{fname1}")
                content_type = "photo"
            else:
                file1.save(os.path.join(app.config["UPLOAD_FOLDER"], fname1))
                saved_name1 = fname1
                content_type = "video"

            saved_name2 = None
            if file2:
                fname2 = secure_filename(file2.filename)
                file2.save(os.path.join(app.config["UPLOAD_FOLDER"], fname2))
                saved_name2 = fname2

            Post.create(
                user=current_user,
                content_type=content_type,
                file_path=saved_name1,
                file_path_2=saved_name2,
                caption=caption,
                is_comparison=True if saved_name2 else False,
            )
            return redirect(url_for("index"))
    return render_template("post_create.html")


# --- 追加ルーティング ---


@app.route("/post/<int:post_id>")
@login_required
def post_detail(post_id):
    post = Post.get_by_id(post_id)
    return render_template("post_detail.html", post=post)

# ... app定義の後 ...


executor = Executor(app)


@app.route("/post/<int:post_id>/analyze", methods=["POST"])
@login_required
def run_analysis(post_id):
    post = Post.get_by_id(post_id)

    v1_path = os.path.join(app.config["UPLOAD_FOLDER"], post.file_path)
    v2_path = os.path.join(app.config["UPLOAD_FOLDER"], post.file_path_2)
    out_filename = f"analyzed_{post.id}.mp4"
    out_path = os.path.join(app.config["UPLOAD_FOLDER"], out_filename)

    # 1. 解析をバックグラウンドに投げる (Tasks API スタイル)
    # 呼び出し後、関数の終了を待たずに次へ進む
    executor.submit(background_analyze_task, post_id, v1_path, v2_path, out_path, out_filename)

    # 2. 即座に「解析中」というメッセージを返してリダイレクト
    flash(
        "AI解析をバックグラウンドで開始しました。完了まで数分かかります。このままお待ちいただくか、後ほどリロードしてください。"
    )
    return redirect(url_for("post_detail", post_id=post_id))


if __name__ == "__main__":
    db.connect()
    db.create_tables([User, Post, Like, Follow])
    app.run(debug=True, port=8000)
