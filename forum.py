import os
import uuid

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from extensions import db
from models import Attachment, Category, Post, Thread, User

forum_bp = Blueprint("forum", __name__)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in current_app.config["ALLOWED_EXTENSIONS"]
    )


def save_attachment(file_storage, post):
    if not file_storage or not file_storage.filename:
        return
    original = secure_filename(file_storage.filename)
    if not original or not allowed_file(original):
        flash(f"File '{file_storage.filename}' tidak diizinkan.", "warning")
        return
    ext = original.rsplit(".", 1)[1].lower()
    stored = f"{uuid.uuid4().hex}.{ext}"
    folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    file_storage.save(os.path.join(folder, stored))
    size = os.path.getsize(os.path.join(folder, stored))
    is_image = ext in {"png", "jpg", "jpeg", "gif", "webp", "bmp"}
    post.attachments.append(
        Attachment(
            stored_name=stored,
            original_name=original,
            is_image=is_image,
            size=size,
        )
    )


@forum_bp.route("/")
def index():
    categories = Category.query.order_by(Category.name).all()
    stats = {
        "threads": Thread.query.count(),
        "posts": Post.query.count(),
        "users": User.query.count(),
    }
    return render_template("index.html", categories=categories, stats=stats)


@forum_bp.route("/kategori/<slug>")
def category(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()
    threads = (
        Thread.query.filter_by(category_id=category.id)
        .order_by(Thread.created_at.desc())
        .all()
    )
    return render_template("forum/category.html", category=category, threads=threads)


@forum_bp.route("/kategori/<slug>/baru", methods=["GET", "POST"])
@login_required
def new_thread(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()

    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        content = (request.form.get("content") or "").strip()
        if len(title) < 3 or len(content) < 3:
            flash("Judul dan isi minimal 3 karakter.", "danger")
        else:
            thread = Thread(title=title, category=category, user_id=current_user.id)
            db.session.add(thread)
            db.session.flush()
            post = Post(
                content=content,
                thread_id=thread.id,
                user_id=current_user.id,
                is_op=True,
            )
            db.session.add(post)
            save_attachment(request.files.get("attachment"), post)
            db.session.commit()
            flash("Thread berhasil dibuat.", "success")
            return redirect(url_for("forum.thread_detail", thread_id=thread.id))

    return render_template("forum/new_thread.html", category=category)


@forum_bp.route("/thread/<int:thread_id>")
def thread_detail(thread_id):
    thread = db.session.get(Thread, thread_id)
    if thread is None:
        abort(404)
    return render_template("forum/thread.html", thread=thread)


@forum_bp.route("/thread/<int:thread_id>/balas", methods=["POST"])
@login_required
def reply(thread_id):
    thread = db.session.get(Thread, thread_id)
    if thread is None:
        abort(404)

    content = (request.form.get("content") or "").strip()
    if not content:
        flash("Balasan tidak boleh kosong.", "danger")
        return redirect(url_for("forum.thread_detail", thread_id=thread.id))

    post = Post(content=content, thread_id=thread.id, user_id=current_user.id)
    db.session.add(post)
    save_attachment(request.files.get("attachment"), post)
    db.session.commit()
    flash("Balasan terkirim.", "success")
    return redirect(url_for("forum.thread_detail", thread_id=thread.id))


@forum_bp.route("/unduh/<int:attachment_id>")
@login_required
def download(attachment_id):
    att = db.session.get(Attachment, attachment_id)
    if att is None:
        abort(404)
    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        att.stored_name,
        as_attachment=True,
        download_name=att.original_name,
    )


@forum_bp.route("/lihat/<int:attachment_id>")
def view_attachment(attachment_id):
    att = db.session.get(Attachment, attachment_id)
    if att is None:
        abort(404)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], att.stored_name)
