#!/bin/bash
echo "🚀 ResumeAI Setup"
python3.10 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install flask flask-sqlalchemy flask-migrate flask-cors psycopg2-binary python-dotenv werkzeug PyPDF2 python-docx pdfminer.six numpy scikit-learn spacy==3.7.4
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_md-3.7.1/en_core_web_md-3.7.1-py3-none-any.whl
cp .env.example .env
echo "✅ Setup done! Edit .env then run: python run.py"
