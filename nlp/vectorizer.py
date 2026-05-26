import logging
from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

class TFIDFMatcher:
    def __init__(self, max_features=5000, ngram_range=(1,2)):
        self.vec = TfidfVectorizer(max_features=max_features, ngram_range=ngram_range,
                                   sublinear_tf=True, min_df=1, analyzer='word',
                                   token_pattern=r'\b[a-zA-Z][a-zA-Z0-9+#.-]{1,}\b')

    def compute_similarity(self, t1, t2):
        if not t1 or not t2: return 0.0
        try:
            m = self.vec.fit_transform([t1, t2])
            return float(cosine_similarity(m[0:1], m[1:2])[0][0])
        except Exception as e:
            logger.warning(f'tfidf single: {e}')
            return 0.0

    def batch_similarity(self, job_text, resume_texts):
        if not job_text or not resume_texts: return [0.0]*len(resume_texts)
        try:
            m = self.vec.fit_transform([job_text] + resume_texts)
            return [float(s) for s in cosine_similarity(m[0:1], m[1:])[0]]
        except Exception as e:
            logger.warning(f'tfidf batch: {e}')
            return [0.0]*len(resume_texts)
