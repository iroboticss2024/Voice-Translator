# translator_core.py

import time
from io import BytesIO
from gtts import gTTS
import cloudinary.uploader
from deep_translator import GoogleTranslator
from config import translations_collection

class TranslatorCore:
    def __init__(self):
        self.languages = {
            'kn': 'Kannada', 'ml': 'Malayalam', 'ta': 'Tamil', 'te': 'Telugu',
            'hi': 'Hindi', 'bn': 'Bengali', 'gu': 'Gujarati', 'mr': 'Marathi',
            'pa': 'Punjabi', 'en': 'English'
        }

    def translate_text(self, text, lang_code):
        translator = GoogleTranslator(source='auto', target=lang_code)
        return translator.translate(text)

    def generate_audio_and_upload(self, text, lang_code):
        tts = gTTS(text=text, lang=lang_code)
        buffer = BytesIO()
        tts.write_to_fp(buffer)
        buffer.seek(0)

        public_id = f"voice_translations/{lang_code}_{int(time.time())}"
        result = cloudinary.uploader.upload_large(
            buffer,
            resource_type="video",
            public_id=public_id,
            overwrite=True,
            format="mp3"
        )
        return result["secure_url"], result["public_id"]

    def save_translation(self, original, translated, lang_code, audio_url, public_id, user_id="anonymous"):
        doc = {
            "original": original,
            "translated": translated,
            "lang_code": lang_code,
            "language": self.languages.get(lang_code, lang_code),
            "audio_url": audio_url,
            "public_id": public_id,
            "timestamp": time.time(),
            "user_id": user_id
        }
        translations_collection.insert_one(doc)
        return doc
