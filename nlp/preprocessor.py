import re
import logging
logger = logging.getLogger(__name__)

class TextPreprocessor:
    def __init__(self, model_name='en_core_web_md'):
        self.nlp = self._load(model_name)

    def _load(self, name):
        import spacy
        for m in [name, 'en_core_web_sm']:
            try:
                nlp = spacy.load(m)
                logger.info(f'spaCy loaded: {m}')
                return nlp
            except OSError:
                continue
        import subprocess, sys
        subprocess.run([sys.executable, '-m', 'spacy', 'download', 'en_core_web_sm'], check=True)
        import spacy
        return spacy.load('en_core_web_sm')

    def clean(self, text):
        if not text: return ''
        text = text.lower()
        text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
        text = re.sub(r'\S+@\S+\.\S+', ' ', text)
        text = re.sub(r'[^\w\s]', ' ', text)
        return re.sub(r'\s+', ' ', text).strip()

    def preprocess(self, text):
        if not text: return ''
        doc = self.nlp(self.clean(text)[:50000])
        return ' '.join(
            t.lemma_ for t in doc
            if not t.is_stop and not t.is_punct and t.is_alpha and len(t.text) > 2
        )

    def get_doc(self, text):
        return self.nlp(text[:20000])
