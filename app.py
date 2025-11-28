from flask import Flask, request, jsonify, render_template
from deep_translator import GoogleTranslator
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
from langdetect import detect

app = Flask(__name__)

LANG_SCRIPTS = {
    "tamil": sanscript.TAMIL,
    "hindi": sanscript.DEVANAGARI,
    "telugu": sanscript.TELUGU,
    "malayalam": sanscript.MALAYALAM,
    "kannada": sanscript.KANNADA,
    "gujarati": sanscript.GUJARATI,
    "bengali": sanscript.BENGALI,
    "oriya": sanscript.ORIYA,
    "english": sanscript.ITRANS,
}

INTERNATIONAL_LANGS = {
    "arabic": "ar",
    "japanese": "ja",
    "chinese": "zh-CN",
    "french": "fr",
    "german": "de",
    "spanish": "es",
    "korean": "ko",
    "russian": "ru",
    "italian": "it",
}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        user_input = request.form["message"]
        output_script = request.form["script"]

        try:
            detected_lang = detect(user_input)
        except:
            detected_lang = "unknown"

        # Translation with Voxera-safe error handling
        try:
            english_meaning = GoogleTranslator(source='auto', target='en').translate(user_input)
        except:
            return jsonify({
                "reply": "⚠️ Voxera Error: Unable to translate at the moment.",
                "meaning": "Translation unavailable.",
                "detected_language": detected_lang,
                "script_used": output_script
            })

        # International target languages
        if output_script.lower() in INTERNATIONAL_LANGS:
            try:
                target_lang_code = INTERNATIONAL_LANGS[output_script.lower()]
                translated = GoogleTranslator(source='auto', target=target_lang_code).translate(user_input)
                final_output = translated
            except:
                final_output = "⚠️ Voxera Error: Failed to translate."
        else:
            # Indian script transliteration
            try:
                script_type = LANG_SCRIPTS.get(output_script.lower(), sanscript.TAMIL)
                final_output = transliterate(english_meaning, sanscript.ITRANS, script_type)
            except:
                final_output = "⚠️ Voxera Error: Unable to convert script."

        return jsonify({
            "reply": final_output,
            "meaning": english_meaning,
            "detected_language": detected_lang,
            "script_used": output_script
        })

    except:
        return jsonify({
            "reply": "⚠️ Voxera Error: Something went wrong.",
            "meaning": "Not Available",
            "detected_language": "unknown",
            "script_used": "unknown"
        })

if __name__ == "__main__":
    app.run(debug=True)
