import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from database import engine, SessionLocal
from models import Base, Post
from process import pick_rarity, pick_effect, apply_random_effect, polaroid_effect, auto_tags_from_image, auto_title_from_image
import cv2
import numpy as np
from sqlalchemy.exc import SQLAlchemyError

UPLOAD_DIR = "uploads"
PROCESSED_DIR = "uploads/processed"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
CORS(app)

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.route("/api/posts", methods=["GET"])
def list_posts():
    db = next(get_db())
    posts = db.query(Post).order_by(Post.id.desc()).all()
    return jsonify([
        {
            "id": p.id,
            "filename": p.filename,
            "display_name": p.display_name,
            "effect": p.effect,
            "rarity": p.rarity,
            "tags": p.tags.split(",") if p.tags else [],
        }
        for p in posts
    ])


@app.route("/api/upload", methods=["POST"])
def upload_image():
    if "image" not in request.files:
        return jsonify({"error": "image is required"}), 400
    img_file = request.files["image"]
    display_name = request.form.get("display_name", "Anonymous")
    filename = img_file.filename or "upload.jpg"
    safe_name = f"{int(np.random.randint(1e9))}_{filename}"
    path = os.path.join(UPLOAD_DIR, safe_name)
    img_file.save(path)

    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({"error": "invalid image"}), 400

    if not display_name.strip():
        display_name = auto_title_from_image(img)

    rarity = pick_rarity()
    effect = pick_effect(rarity)
    processed = apply_random_effect(img, effect)
    processed = polaroid_effect(processed, caption=display_name)
    tags = auto_tags_from_image(img)
    out_name = f"processed_{safe_name}"
    out_path = os.path.join(PROCESSED_DIR, out_name)
    cv2.imwrite(out_path, processed)

    db = next(get_db())
    post = Post(
        filename=out_name,
        display_name=display_name,
        effect=effect,
        rarity=rarity,
        tags=','.join(tags),
    )
    db.add(post)
    db.commit()
    db.refresh(post)

    return jsonify({
        "id": post.id,
        "file": f"/api/file/{out_name}",
        "rarity": rarity,
        "effect": effect,
        "tags": tags,
    })


@app.route("/api/file/<path:name>")
def serve_file(name):
    return send_from_directory(PROCESSED_DIR, name)


@app.route("/api/posts/<int:post_id>", methods=["DELETE"])
def delete_post(post_id):
    db = next(get_db())
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        return jsonify({"error": "Post not found"}), 404
    file_path = os.path.join(PROCESSED_DIR, post.filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    try:
        db.delete(post)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Failed to delete post"}), 500
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
