import logging
from flask import Blueprint, current_app, jsonify, request
from app import db
from models.models import JobDescription, MatchResult, Resume

logger   = logging.getLogger(__name__)
match_bp = Blueprint('match', __name__)
_cache   = {}

def _nlp():
    if 'p' not in _cache:
        from nlp.preprocessor     import TextPreprocessor
        from nlp.vectorizer       import TFIDFMatcher
        from nlp.skill_extractor  import SkillExtractor
        from nlp.semantic_matcher import SemanticMatcher
        cfg = current_app.config
        _cache['p'] = TextPreprocessor(cfg.get('SPACY_MODEL','en_core_web_md'))
        _cache['t'] = TFIDFMatcher(cfg['TFIDF_MAX_FEATURES'], cfg['TFIDF_NGRAM_RANGE'])
        _cache['s'] = SkillExtractor()
        _cache['m'] = SemanticMatcher(_cache['p'].nlp)
    return _cache['p'], _cache['t'], _cache['s'], _cache['m']

def _label(score, cfg):
    if score >= cfg['STRONG_MATCH']:   return 'Strong Match'
    if score >= cfg['MODERATE_MATCH']: return 'Moderate Match'
    return 'Weak Match'

@match_bp.route('/run', methods=['POST'])
def run_matching():
    try:
        data       = request.get_json(force=True, silent=True) or {}
        job_id     = data.get('job_id')
        resume_ids = data.get('resume_ids')
        if not job_id:
            return jsonify({'success':False,'error':'job_id required.'}), 400

        job     = JobDescription.query.get_or_404(job_id)
        resumes = (Resume.query.filter(Resume.id.in_(resume_ids)).all()
                   if resume_ids else Resume.query.all())
        if not resumes:
            return jsonify({'success':False,'error':'No resumes found. Please upload resumes first.'}), 404

        prep, tfidf, sk, sem = _nlp()
        cfg      = current_app.config
        job_proc = job.processed_text or prep.preprocess(job.raw_text)
        r_procs  = [r.processed_text or prep.preprocess(r.raw_text) for r in resumes]
        t_scores = tfidf.batch_similarity(job_proc, r_procs)
        matches  = []

        for i, (resume, ts) in enumerate(zip(resumes, t_scores)):
            ss  = sem.compute_similarity(job_proc, r_procs[i])
            rsk = resume.extracted_skills or sk.extract_skills(resume.raw_text)
            jsk = job.required_skills     or sk.extract_skills(job.raw_text)
            sk_s, matched, missing = sk.compute_skill_match(rsk, jsk)
            overall = (cfg['TFIDF_WEIGHT']*ts + cfg['SEMANTIC_WEIGHT']*ss + cfg['SKILL_WEIGHT']*sk_s) * 100

            ex = MatchResult.query.filter_by(resume_id=resume.id, job_id=job.id).first()
            if ex: db.session.delete(ex); db.session.flush()

            m = MatchResult(
                resume_id=resume.id, job_id=job.id,
                overall_score=round(overall,2), tfidf_score=round(ts*100,2),
                semantic_score=round(ss*100,2), skill_score=round(sk_s*100,2),
                matched_skills=matched, missing_skills=missing,
                recommendation=_label(overall, cfg),
            )
            db.session.add(m); matches.append(m)

        db.session.flush()
        matches.sort(key=lambda x: x.overall_score, reverse=True)
        for rank, m in enumerate(matches, 1): m.rank = rank
        db.session.commit()

        return jsonify({
            'success':True,
            'message':f'Matched {len(matches)} resumes against "{job.title}".',
            'job_id':job_id, 'results':[m.to_dict() for m in matches]
        })
    except Exception as e:
        logger.error(f'run_matching: {e}', exc_info=True)
        db.session.rollback()
        return jsonify({'success':False,'error':'Matching failed. Please try again.'}), 500

@match_bp.route('/results/<int:job_id>', methods=['GET'])
def get_results(job_id):
    try:
        job  = JobDescription.query.get_or_404(job_id)
        rows = MatchResult.query.filter_by(job_id=job_id).order_by(MatchResult.rank).all()
        return jsonify({'success':True,'job':job.to_dict(),'data':[m.to_dict() for m in rows],'count':len(rows)})
    except Exception as e:
        logger.error(e); return jsonify({'success':False,'error':'Could not load results.'}), 500

@match_bp.route('/stats', methods=['GET'])
def stats():
    try:
        cfg = current_app.config
        avg = db.session.query(db.func.avg(MatchResult.overall_score)).scalar() or 0.0
        return jsonify({
            'success':True,
            'stats':{
                'total_resumes': Resume.query.count(),
                'total_jobs':    JobDescription.query.count(),
                'total_matches': MatchResult.query.count(),
                'avg_score':     round(float(avg),1),
                'strong':   MatchResult.query.filter(MatchResult.overall_score >= cfg['STRONG_MATCH']).count(),
                'moderate': MatchResult.query.filter(MatchResult.overall_score >= cfg['MODERATE_MATCH'], MatchResult.overall_score < cfg['STRONG_MATCH']).count(),
                'weak':     MatchResult.query.filter(MatchResult.overall_score < cfg['MODERATE_MATCH']).count(),
            },
            'recent': [m.to_dict() for m in MatchResult.query.order_by(MatchResult.created_at.desc()).limit(8).all()]
        })
    except Exception as e:
        logger.error(e); return jsonify({'success':False,'error':'Could not load stats.'}), 500
