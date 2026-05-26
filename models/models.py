from datetime import datetime
from app import db


class Resume(db.Model):
    __tablename__ = 'resumes'
    id               = db.Column(db.Integer, primary_key=True)
    candidate_name   = db.Column(db.String(200), nullable=False)
    email            = db.Column(db.String(200), default='')
    phone            = db.Column(db.String(60),  default='')
    raw_text         = db.Column(db.Text, nullable=False)
    processed_text   = db.Column(db.Text, default='')
    extracted_skills = db.Column(db.JSON, default=list)
    filename         = db.Column(db.String(300), default='')
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)
    match_results    = db.relationship('MatchResult', backref='resume', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id, 'candidate_name': self.candidate_name,
            'email': self.email, 'phone': self.phone,
            'extracted_skills': self.extracted_skills or [],
            'skill_count': len(self.extracted_skills or []),
            'filename': self.filename,
            'text_preview': (self.raw_text[:300] + '…') if self.raw_text else '',
            'created_at': self.created_at.strftime('%b %d, %Y'),
        }


class JobDescription(db.Model):
    __tablename__ = 'job_descriptions'
    id                  = db.Column(db.Integer, primary_key=True)
    title               = db.Column(db.String(300), nullable=False)
    company             = db.Column(db.String(200), default='')
    location            = db.Column(db.String(200), default='')
    raw_text            = db.Column(db.Text, nullable=False)
    processed_text      = db.Column(db.Text, default='')
    required_skills     = db.Column(db.JSON, default=list)
    experience_required = db.Column(db.String(100), default='')
    job_type            = db.Column(db.String(100), default='Full-time')
    created_at          = db.Column(db.DateTime, default=datetime.utcnow)
    match_results       = db.relationship('MatchResult', backref='job', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id, 'title': self.title,
            'company': self.company, 'location': self.location,
            'required_skills': self.required_skills or [],
            'skill_count': len(self.required_skills or []),
            'experience_required': self.experience_required,
            'job_type': self.job_type,
            'text_preview': (self.raw_text[:300] + '…') if self.raw_text else '',
            'created_at': self.created_at.strftime('%b %d, %Y'),
        }


class MatchResult(db.Model):
    __tablename__ = 'match_results'
    id             = db.Column(db.Integer, primary_key=True)
    resume_id      = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    job_id         = db.Column(db.Integer, db.ForeignKey('job_descriptions.id'), nullable=False)
    overall_score  = db.Column(db.Float, nullable=False)
    tfidf_score    = db.Column(db.Float, default=0.0)
    semantic_score = db.Column(db.Float, default=0.0)
    skill_score    = db.Column(db.Float, default=0.0)
    matched_skills = db.Column(db.JSON, default=list)
    missing_skills = db.Column(db.JSON, default=list)
    recommendation = db.Column(db.String(50), default='')
    rank           = db.Column(db.Integer, default=0)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('resume_id', 'job_id', name='uq_resume_job'),
        db.Index('idx_job_score', 'job_id', 'overall_score'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'resume_id': self.resume_id,
            'job_id': self.job_id,
            'candidate_name':  self.resume.candidate_name  if self.resume else '',
            'candidate_email': self.resume.email           if self.resume else '',
            'job_title':       self.job.title              if self.job    else '',
            'company':         self.job.company            if self.job    else '',
            'overall_score':   round(self.overall_score,  2),
            'tfidf_score':     round(self.tfidf_score,    2),
            'semantic_score':  round(self.semantic_score, 2),
            'skill_score':     round(self.skill_score,    2),
            'matched_skills':  self.matched_skills or [],
            'missing_skills':  self.missing_skills or [],
            'recommendation':  self.recommendation,
            'rank':            self.rank,
            'created_at':      self.created_at.strftime('%b %d, %Y'),
        }
