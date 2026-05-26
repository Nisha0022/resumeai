import logging

from flask import Blueprint, jsonify, request

from app import db

from models.models import JobDescription

logger = logging.getLogger(__name__)

job_bp = Blueprint('jobs', __name__)


# =========================
# GET ALL JOBS
# =========================

@job_bp.route('/', methods=['GET'])
def get_jobs():

    try:

        jobs = JobDescription.query.order_by(
            JobDescription.created_at.desc()
        ).all()

        return jsonify({
            'success': True,
            'data': [j.to_dict() for j in jobs]
        })

    except Exception as e:

        logger.error(e)

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =========================
# GET SINGLE JOB
# =========================

@job_bp.route('/<int:jid>', methods=['GET'])
def get_job(jid):

    try:

        job = JobDescription.query.get_or_404(jid)

        return jsonify({
            'success': True,
            'data': job.to_dict()
        })

    except Exception as e:

        logger.error(e)

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =========================
# CREATE JOB
# =========================

@job_bp.route('/', methods=['POST'])
def create_job():

    try:

        data = request.get_json()

        title = data.get('title', '').strip()

        description = data.get('description', '').strip()

        company = data.get('company', '').strip()

        if not title or not description:

            return jsonify({
                'success': False,
                'error': 'Title and description required'
            }), 400

        job = JobDescription(
            title=title,
            company=company,
            raw_text=description,
            processed_text=description[:3000]
        )

        db.session.add(job)

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Job created successfully',
            'data': job.to_dict()
        })

    except Exception as e:

        logger.error(e)

        db.session.rollback()

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =========================
# UPDATE JOB
# =========================

@job_bp.route('/<int:jid>', methods=['PUT'])
def update_job(jid):

    try:

        job = JobDescription.query.get_or_404(jid)

        data = request.get_json()

        job.title = data.get('title', job.title)

        job.company = data.get('company', job.company)

        desc = data.get('description', job.raw_text)

        job.raw_text = desc

        job.processed_text = desc[:3000]

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Job updated successfully',
            'data': job.to_dict()
        })

    except Exception as e:

        logger.error(e)

        db.session.rollback()

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =========================
# DELETE JOB
# =========================

@job_bp.route('/<int:jid>', methods=['DELETE'])
def delete_job(jid):

    try:

        job = JobDescription.query.get_or_404(jid)

        db.session.delete(job)

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Job deleted successfully'
        })

    except Exception as e:

        logger.error(e)

        db.session.rollback()

        return jsonify({
            'success': False,
            'error': str(e)
        }), 500