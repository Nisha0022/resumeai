from flask import Blueprint, render_template
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():   return render_template('index.html',   page='dashboard')

@main_bp.route('/resumes')
def resumes(): return render_template('resumes.html', page='resumes')

@main_bp.route('/jobs')
def jobs():    return render_template('jobs.html',    page='jobs')

@main_bp.route('/results')
@main_bp.route('/results/<int:job_id>')
def results(job_id=None):
    return render_template('results.html', page='results', preload_job_id=job_id)
