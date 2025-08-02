# app.py

from flask import Flask, request, jsonify, render_template
from translator_core import TranslatorCore
from config import translations_collection
import cloudinary.uploader

app = Flask(__name__)
core = TranslatorCore()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/translate", methods=["POST"])
def translate():
    data = request.json
    text = data.get("text")
    langs = data.get("languages")
    user_id = data.get("user_id", "anonymous")

    if not text or not langs:
        return jsonify({"error": "Missing text or languages"}), 400

    results = []
    for lang_code in langs:
        try:
            translated = core.translate_text(text, lang_code)
            audio_url, public_id = core.generate_audio_and_upload(translated, lang_code)
            record = core.save_translation(text, translated, lang_code, audio_url, public_id, user_id)
            results.append({
                "language": record["language"],
                "translated_text": record["translated"],
                "audio_url": record["audio_url"]
            })
        except Exception as e:
            results.append({"language": lang_code, "error": str(e)})

    return jsonify(results)

@app.route("/history")
def history():
    user_id = request.args.get("user_id")
    query = {"user_id": user_id} if user_id else {}
    docs = translations_collection.find(query).sort("timestamp", -1)
    results = []
    for doc in docs:
        results.append({
            "language": doc.get("language"),
            "translated_text": doc.get("translated"),
            "audio_url": doc.get("audio_url")
        })
    return jsonify(results)

@app.route("/delete", methods=["POST"])
def delete_audio():
    data = request.json
    audio_url = data.get("audio_url")
    user_id = data.get("user_id")

    if not audio_url:
        return jsonify({"error": "Missing audio_url"}), 400

    doc = translations_collection.find_one({"audio_url": audio_url})
    if not doc:
        return jsonify({"error": "Record not found"}), 404
    if user_id and doc.get("user_id") != user_id:
        return jsonify({"error": "Unauthorized"}), 403

    public_id = doc.get("public_id")
    try:
        cloudinary.uploader.destroy(public_id, resource_type="video")
    except Exception:
        pass

    translations_collection.delete_one({"_id": doc["_id"]})
    return jsonify({"message": "Deleted"}), 200
@app.route("/languages")
def languages():
    return jsonify(core.languages)


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

