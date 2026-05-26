import os
import logging
from flask import Blueprint, current_app, jsonify, request
from werkzeug.utils import secure_filename
from app import db
from models.models import Resume

logger = logging.getLogger(__name__)

resume_bp = Blueprint('resume', __name__)

ALLOWED = {'pdf', 'docx', 'txt'}


def _allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED


def _extract_text(path, ext):

    ext = ext.lower()

    try:

        if ext == 'pdf':

            # PDFMINER
            try:
                from pdfminer.high_level import extract_text

                text = extract_text(path)

                if text and text.strip():
                    return text.strip()

            except Exception as e:
                logger.warning(f'pdfminer failed: {e}')

            # PYPDF2 FALLBACK
            try:
                import PyPDF2

                with open(path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)

                    text = ''

                    for page in reader.pages:
                        text += page.extract_text() or ''

                    return text.strip()

            except Exception as e:
                logger.warning(f'PyPDF2 failed: {e}')

            return ''

        elif ext == 'docx':

            try:
                from docx import Document

                doc = Document(path)

                return '\n'.join(p.text for p in doc.paragraphs)

            except Exception as e:
                logger.warning(f'DOCX failed: {e}')
                return ''

        else:

            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()

    except Exception as e:
        logger.error(f'Extract text failed: {e}')
        return ''


def _extract_contact(text):

    import re

    data = {
        'name': '',
        'email': '',
        'phone': ''
    }

    try:

        emails = re.findall(
            r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}',
            text
        )

        if emails:
            data['email'] = emails[0]

        phones = re.findall(
            r'(\+?\d[\d\s\-]{8,}\d)',
            text
        )

        if phones:
            data['phone'] = phones[0]

        lines = [x.strip() for x in text.split('\n') if x.strip()]

        if lines:
            first = lines[0].split()

            if 1 < len(first) <= 4:
                data['name'] = ' '.join(first)

    except Exception as e:
        logger.warning(f'Contact extraction failed: {e}')

    return data


def _extract_skills(text):

    try:

        from nlp.skill_extractor import SkillExtractor

        return SkillExtractor().extract_skills(text)

    except Exception as e:

        logger.warning(f'Skill extraction failed: {e}')

        return []


# ==============================
# GET ALL RESUMES
# ==============================

@resume_bp.route('/', methods=['GET'])
def get_resumes():

    resumes = Resume.query.order_by(
        Resume.created_at.desc()
    ).all()

    return jsonify({
        'success': True,
        'data': [r.to_dict() for r in resumes]
    })


# ==============================
# UPLOAD RESUME
# ==============================

@resume_bp.route('/upload', methods=['POST'])
def upload_resume():

    try:

        if 'file' not in request.files:

            return jsonify({
                'success': False,
                'error': 'No file uploaded.'
            }), 400

        file = request.files['file']

        if file.filename == '':

            return jsonify({
                'success': False,
                'error': 'No selected file.'
            }), 400

        if not _allowed(file.filename):

            return jsonify({
                'success': False,
                'error': 'Only PDF, DOCX, TXT allowed.'
            }), 400

        filename = secure_filename(file.filename)

        upload_folder = current_app.config['UPLOAD_FOLDER']

        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, filename)

        file.save(filepath)

        ext = filename.rsplit('.', 1)[1].lower()

        raw_text = _extract_text(filepath, ext)

        if not raw_text.strip():

            return jsonify({
                'success': False,
                'error': 'Could not extract text from file.'
            }), 400

        contact = _extract_contact(raw_text)

        skills = _extract_skills(raw_text)

        candidate_name = (
            contact.get('name')
            or filename.rsplit('.', 1)[0]
        )

        resume = Resume(
            candidate_name=candidate_name,
            email=contact.get('email', ''),
            phone=contact.get('phone', ''),
            raw_text=raw_text,
            processed_text=raw_text[:3000],
            extracted_skills=skills,
            filename=filename
        )

        db.session.add(resume)

        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'Resume uploaded successfully for {candidate_name}',
            'data': resume.to_dict()
        })

    except Exception as e:

        logger.error(f'UPLOAD ERROR: {e}', exc_info=True)

        db.session.rollback()

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==============================
# GET SINGLE RESUME
# ==============================

@resume_bp.route('/<int:rid>', methods=['GET'])
def get_resume(rid):

    resume = Resume.query.get_or_404(rid)

    data = resume.to_dict()

    data['raw_text'] = resume.raw_text

    return jsonify({
        'success': True,
        'data': data
    })


# ==============================
# DELETE RESUME
# ==============================

@resume_bp.route('/<int:rid>', methods=['DELETE'])
def delete_resume(rid):

    try:

        resume = Resume.query.get_or_404(rid)

        db.session.delete(resume)

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Resume deleted.'
        })

    except Exception as e:

        db.session.rollback()

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500