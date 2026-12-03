Hindi Government Document Assistant

Setup:
1. Install Python 3.10+ and Tesseract OCR (with the Hindi "hin" language pack)
2. python -m venv venv
3. Activate virtual environment source .venv/bin/activate
4. pip install -r requirements.txt
5. Rename .env.example to .env and put your own Gemini API key in it
6. If Tesseract is not in C:\Program Files\Tesseract-OCR, edit the path in ocr_utils.py

Run:
streamlit run app.py