from flask import Flask, request, jsonify
from flask_cors import CORS
from googletrans import Translator, LANGUAGES
import ssl

app = Flask(__name__)
CORS(app)

# Global translator instance (lazy initialization)
translator = None

def get_translator():
    global translator
    if translator is None:
        try:
            # Create SSL context that doesn't verify certificates (workaround for SSL issues)
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            translator = Translator(
                service_urls=[
                    'translate.googleapis.com',
                    'translate.google.com',
                    'translate.google.co.kr'
                ]
            )
        except Exception as e:
            print(f"Error initializing translator: {e}")
            raise
    return translator

@app.route('/translate', methods=['POST'])
def translate():
    try:
        # Parse JSON request
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
            
        text = data.get('text', '')
        src_lang = data.get('sourceLang', 'auto')
        dest_lang = data.get('targetLang', 'en')
        
        if not text:
            return jsonify({'error': 'Text field is required'}), 400

        print(f"[DEBUG] Translation request: text='{text[:50]}...', src={src_lang}, dest={dest_lang}")
        
        # Perform translation using googletrans
        translator_instance = get_translator()
        result = translator_instance.translate(text, src=src_lang, dest=dest_lang)

        print(f"[DEBUG] Translation successful: {result.text[:50]}...")

        # Return the translation result
        response_data = {
            'original': result.origin,
            'translated': result.text,
            'src_lang': result.src,
            'dest_lang': result.dest,
            'pronunciation': result.pronunciation if hasattr(result, 'pronunciation') and result.pronunciation else ''
        }
        
        return jsonify(response_data), 200
        
    except Exception as e:
        print(f"[ERROR] Translation error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/languages', methods=['GET'])
def get_languages():
    """Return a list of supported languages."""
    return jsonify(LANGUAGES)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=3000, debug=True)