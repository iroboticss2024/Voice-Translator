# config.py

import cloudinary
from pymongo import MongoClient

# Cloudinary setup
cloudinary.config(
    cloud_name="dauvomn3j",
    api_key="589838444156542",
    api_secret="YIgrsA3HRZcOCkdvR-OrBsBLBiI"
)

# MongoDB setup
client = MongoClient("mongodb+srv://Irobotics:Irobotics2024@cluster0.qihjxe4.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db = client["voice_translator"]
translations_collection = db["translations"]
