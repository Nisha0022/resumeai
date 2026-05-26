import re
from typing import Dict, List, Set, Tuple

SKILLS_DB: Dict[str, List[str]] = {
    'programming': ['python','java','javascript','typescript','c++','c#','c','ruby','go','rust','swift','kotlin','scala','r','php','bash','shell','dart','matlab','vba'],
    'web_frontend': ['react','angular','vue','nextjs','svelte','html','css','html5','css3','bootstrap','tailwind','jquery','redux','webpack'],
    'web_backend': ['flask','django','fastapi','express','spring','springboot','laravel','rails','asp.net','nestjs','rest api','graphql','grpc'],
    'databases': ['mysql','postgresql','mongodb','redis','sqlite','oracle','sql server','dynamodb','elasticsearch','firebase','sql','nosql'],
    'cloud_devops': ['aws','azure','gcp','docker','kubernetes','terraform','ansible','jenkins','github actions','gitlab ci','linux','nginx','ci/cd','devops','heroku'],
    'ml_ai': ['machine learning','deep learning','tensorflow','pytorch','keras','scikit-learn','nlp','pandas','numpy','opencv','huggingface','bert','llm','data science'],
    'security': ['cybersecurity','penetration testing','vapt','ethical hacking','siem','soc','digital forensics','kali linux','wireshark','metasploit','burp suite','nmap','owasp','splunk','incident response','malware analysis','ids','ips','vpn','xss','sql injection'],
    'tools': ['git','github','gitlab','jira','postman','docker','figma','vs code','intellij','npm','pip','maven'],
    'soft_skills': ['leadership','communication','teamwork','problem solving','project management','agile','scrum','mentoring'],
}

ALL_SKILLS: Set[str] = {s for skills in SKILLS_DB.values() for s in skills}
SHORT = {'c','r','go','sql','aws','gcp','css','git','soc','iam','ids','ips','vpn','xss','ml','ai','c#','c++'}

class SkillExtractor:
    def __init__(self):
        self._patterns = {
            s: re.compile(
                r'(?<![a-zA-Z0-9])' + re.escape(s) + r'(?![a-zA-Z0-9])'
                if s in SHORT or len(s) <= 3 else re.escape(s),
                re.IGNORECASE
            ) for s in ALL_SKILLS
        }

    def extract_skills(self, text: str) -> List[str]:
        if not text: return []
        return sorted(s for s, p in self._patterns.items() if p.search(text))

    def compute_skill_match(self, resume_skills, job_skills) -> Tuple[float, List[str], List[str]]:
        if not job_skills: return 0.0, [], []
        rs = {s.lower() for s in resume_skills}
        js = {s.lower() for s in job_skills}
        matched = sorted(rs & js)
        missing = sorted(js - rs)
        return len(matched) / len(js), matched, missing
