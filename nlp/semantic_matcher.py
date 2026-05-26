import logging
logger = logging.getLogger(__name__)

class SemanticMatcher:
    def __init__(self, nlp):
        self.nlp = nlp
        self._has_vec = self._check()

    def _check(self):
        try: return self.nlp('test').has_vector
        except: return False

    def compute_similarity(self, t1, t2):
        if not t1 or not t2: return 0.0
        if not self._has_vec: return self._jaccard(t1, t2)
        try:
            d1, d2 = self.nlp(t1[:8000]), self.nlp(t2[:8000])
            if not d1.has_vector or not d2.has_vector: return self._jaccard(t1, t2)
            return max(0.0, min(1.0, float(d1.similarity(d2))))
        except Exception as e:
            logger.warning(f'semantic: {e}')
            return 0.0

    def _jaccard(self, t1, t2):
        s1, s2 = set(t1.lower().split()), set(t2.lower().split())
        if not s1 or not s2: return 0.0
        return len(s1 & s2) / len(s1 | s2)
