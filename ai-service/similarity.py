import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import Set, Tuple, List, Dict, Any
from embed_model import get_single_embedding
import re
import openai
import os
from collections import Counter
import json
import importlib.util

# Load trainingterms.json once at module load
TRAINING_TERMS_PATH = os.path.join(os.path.dirname(__file__), 'trainingterms.json')
with open(TRAINING_TERMS_PATH, 'r') as f:
    _TRAINING_TERMS_RAW = json.load(f)

# Flatten all terms from the JSON into a set for fast lookup
_TRAINING_TERMS_SET = set()
def _flatten_terms(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            _flatten_terms(v)
    elif isinstance(obj, list):
        for item in obj:
            _flatten_terms(item)
    elif isinstance(obj, str):
        _TRAINING_TERMS_SET.add(obj.lower())
_flatten_terms(_TRAINING_TERMS_RAW)


def validate_technical_skills_fallback(keywords: List[str]) -> List[str]:
    """
    Enhanced fallback function to validate technical skills without OpenAI API.
    
    Args:
        keywords (List[str]): List of potential keywords/skills
        
    Returns:
        List[str]: List of validated technical skills only
    """
    # Comprehensive list of technical skills with categories
    technical_skills_set = {
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala',
        'r', 'matlab', 'perl', 'bash', 'shell', 'sql', 'html', 'css', 'sass', 'less', 'dart', 'elixir', 'clojure', 'haskell',
        'f#', 'vb.net', 'objective-c', 'assembly', 'cobol', 'fortran', 'pascal', 'ada', 'lisp', 'prolog', 'erlang',
        
        # Frameworks and Libraries
        'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring', 'laravel', 'rails',
        'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'matplotlib', 'seaborn', 'plotly', 'bokeh',
        'bootstrap', 'tailwind', 'jquery', 'axios', 'lodash', 'moment.js', 'next.js', 'nuxt.js', 'gatsby',
        'fastapi', 'fastify', 'koa', 'hapi', 'sails.js', 'meteor', 'ember.js', 'backbone.js', 'aurelia',
        'asp.net', 'dotnet', '.net core', 'entity framework', 'nhibernate', 'dapper', 'linq',
        'hibernate', 'mybatis', 'jpa', 'jdbc', 'servlet', 'jsp', 'jsf', 'struts', 'spring mvc',
        'symfony', 'codeigniter', 'cakephp', 'yii', 'zend', 'phalcon', 'slim',
        'sinatra', 'hanami', 'grape', 'padrino', 'jekyll', 'middleman',
        'gin', 'echo', 'fiber', 'iris', 'revel', 'beego', 'martini',
        'actix', 'rocket', 'axum', 'warp', 'hyper', 'tokio',
        'swiftui', 'uikit', 'cocoa', 'cocoa touch', 'core data', 'core animation',
        'android sdk', 'kotlin android', 'jetpack compose', 'room', 'retrofit', 'okhttp',
        'flutter', 'dart flutter', 'react native', 'xamarin', 'ionic', 'cordova', 'phonegap',
        
        # Databases
        'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'sqlite', 'oracle', 'sql server',
        'cassandra', 'dynamodb', 'firebase', 'supabase', 'couchdb', 'neo4j', 'influxdb', 'timescaledb',
        'mariadb', 'percona', 'cockroachdb', 'tidb', 'clickhouse', 'snowflake', 'bigquery', 'redshift',
        'hbase', 'hive', 'impala', 'presto', 'druid', 'kylin', 'kudu', 'phoenix',
        
        # Cloud and DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'gitlab', 'github', 'bitbucket',
        'terraform', 'ansible', 'chef', 'puppet', 'nginx', 'apache', 'vault', 'consul',
        'aws lambda', 'azure functions', 'google cloud functions', 'serverless', 'ec2', 's3', 'rds',
        'elastic beanstalk', 'ecs', 'eks', 'fargate', 'cloudformation', 'cloudwatch', 'route53',
        'azure vm', 'azure app service', 'azure container instances', 'azure kubernetes service',
        'google compute engine', 'google app engine', 'google cloud run', 'google kubernetes engine',
        'docker swarm', 'helm', 'istio', 'linkerd', 'prometheus', 'grafana', 'jaeger', 'zipkin',
        'elk stack', 'elasticsearch', 'logstash', 'kibana', 'fluentd', 'filebeat', 'metricbeat',
        'jenkins pipeline', 'gitlab ci', 'github actions', 'circleci', 'travis ci', 'bamboo',
        'sonarqube', 'nexus', 'artifactory', 'maven', 'gradle', 'npm', 'yarn', 'pip', 'conda',
        'virtualenv', 'dockerfile', 'docker-compose', 'kubernetes yaml', 'helm charts',
        'terraform modules', 'cloudformation templates', 'pulumi', 'ansible playbooks',
        'chef cookbooks', 'puppet manifests', 'salt states', 'vagrant', 'packer',
        
        # Tools and Platforms
        'git', 'svn', 'jira', 'confluence', 'slack', 'teams', 'zoom', 'figma', 'sketch', 'adobe',
        'tableau', 'power bi', 'excel', 'word', 'powerpoint', 'outlook', 'notion', 'trello',
        'asana', 'monday.com', 'clickup', 'linear', 'linear.app', 'clubhouse', 'pivotal tracker',
        'postman', 'insomnia', 'swagger', 'openapi', 'graphql playground', 'apollo studio',
        'vscode', 'intellij', 'eclipse', 'netbeans', 'vim', 'emacs', 'sublime text', 'atom',
        'xcode', 'android studio', 'visual studio', 'rider', 'resharper', 'dotpeek',
        'wireshark', 'fiddler', 'charles proxy', 'burp suite', 'nmap', 'metasploit',
        
        # Methodologies
        'agile', 'scrum', 'kanban', 'waterfall', 'devops', 'ci/cd', 'tdd', 'bdd', 'lean',
        'six sigma', 'kaizen', 'kanban', 'scrum master', 'product owner', 'sprint planning',
        'retrospective', 'daily standup', 'sprint review', 'sprint retrospective',
        
        # Operating Systems
        'linux', 'unix', 'windows', 'macos', 'ubuntu', 'centos', 'debian', 'fedora',
        'red hat', 'suse', 'arch linux', 'gentoo', 'slackware', 'freebsd', 'openbsd',
        'windows server', 'windows 10', 'windows 11', 'macos monterey', 'macos ventura',
        
        # Other Technical Skills
        'machine learning', 'deep learning', 'ai', 'artificial intelligence', 'data science',
        'big data', 'hadoop', 'spark', 'kafka', 'microservices', 'api', 'rest', 'graphql',
        'web development', 'mobile development', 'ios', 'android', 'flutter', 'react native',
        'cybersecurity', 'penetration testing', 'network security', 'blockchain', 'cryptography',
        'computer vision', 'nlp', 'natural language processing', 'robotics', 'iot', 'internet of things',
        'cloud computing', 'serverless', 'lambda', 'ec2', 's3', 'rds', 'elastic beanstalk',
        'kubernetes', 'docker swarm', 'helm', 'istio', 'prometheus', 'grafana', 'elk stack',
        'jenkins', 'gitlab ci', 'github actions', 'circleci', 'travis ci', 'bamboo',
        'sonarqube', 'nexus', 'artifactory', 'maven', 'gradle', 'npm', 'yarn', 'pip', 'conda',
        'virtualenv', 'dockerfile', 'docker-compose', 'kubernetes yaml', 'helm charts',
        'terraform', 'cloudformation', 'pulumi', 'ansible playbooks', 'chef cookbooks',
        'puppet manifests', 'salt states', 'vagrant', 'packer', 'terraform modules',
        'aws lambda', 'azure functions', 'google cloud functions', 'serverless framework',
        'apache kafka', 'apache spark', 'apache flink', 'apache beam', 'apache airflow',
        'apache zeppelin', 'jupyter', 'jupyterlab', 'google colab', 'kaggle',
        'tensorboard', 'mlflow', 'kubeflow', 'sagemaker', 'azure ml', 'google ai platform',
        'hugging face', 'transformers', 'bert', 'gpt', 'openai', 'langchain', 'llama',
        'stable diffusion', 'midjourney', 'dall-e', 'computer vision', 'opencv', 'pillow',
        'scikit-image', 'image processing', 'video processing', 'ffmpeg', 'gstreamer',
        'web scraping', 'beautiful soup', 'scrapy', 'selenium', 'playwright', 'puppeteer',
        'data engineering', 'etl', 'elt', 'data pipeline', 'data warehouse', 'data lake',
        'snowflake', 'databricks', 'airbyte', 'fivetran', 'talend', 'informatica',
        'business intelligence', 'data visualization', 'dashboard', 'reporting',
        'statistical analysis', 'hypothesis testing', 'a/b testing', 'experiment design',
        'monte carlo', 'bayesian statistics', 'time series analysis', 'forecasting',
        'recommendation systems', 'search algorithms', 'optimization', 'linear programming',
        'genetic algorithms', 'neural networks', 'cnn', 'rnn', 'lstm', 'gru', 'transformer',
        'attention mechanism', 'reinforcement learning', 'q-learning', 'deep q-network',
        'policy gradient', 'actor-critic', 'multi-agent systems', 'game theory',
        'distributed systems', 'microservices architecture', 'event-driven architecture',
        'message queues', 'pub/sub', 'event sourcing', 'cqrs', 'domain-driven design',
        'clean architecture', 'hexagonal architecture', 'layered architecture',
        'monolithic', 'soa', 'service-oriented architecture', 'api gateway', 'load balancer',
        'reverse proxy', 'cdn', 'content delivery network', 'caching', 'redis cache',
        'memcached', 'varnish', 'nginx cache', 'database optimization', 'query optimization',
        'indexing', 'partitioning', 'sharding', 'replication', 'backup', 'disaster recovery',
        'high availability', 'fault tolerance', 'circuit breaker', 'bulkhead pattern',
        'retry pattern', 'timeout', 'rate limiting', 'throttling', 'authentication',
        'authorization', 'oauth', 'jwt', 'saml', 'ldap', 'active directory', 'kerberos',
        'ssl', 'tls', 'https', 'certificates', 'public key infrastructure', 'pki',
        'encryption', 'hashing', 'bcrypt', 'argon2', 'sha', 'md5', 'aes', 'rsa', 'ecc',
        'elliptic curve cryptography', 'zero-knowledge proofs', 'homomorphic encryption',
        'secure multi-party computation', 'privacy-preserving', 'gdpr', 'data privacy',
        'compliance', 'audit', 'logging', 'monitoring', 'alerting', 'metrics', 'tracing',
        'distributed tracing', 'jaeger', 'zipkin', 'opentelemetry', 'prometheus', 'grafana',
        'datadog', 'new relic', 'splunk', 'elk', 'elasticsearch', 'logstash', 'kibana',
        'fluentd', 'filebeat', 'metricbeat', 'heartbeat', 'auditbeat', 'packetbeat',
        'apm', 'application performance monitoring', 'rum', 'real user monitoring',
        'synthetic monitoring', 'uptime monitoring', 'health checks', 'load testing',
        'stress testing', 'performance testing', 'jmeter', 'gatling', 'k6', 'artillery',
        'locust', 'vegeta', 'wrk', 'ab', 'apache benchmark', 'siege', 'hey', 'bombardier'
    }
    
    # Filter keywords to only include technical skills
    validated_skills = []
    for keyword in keywords:
        keyword_lower = keyword.lower().strip()
        # Check for exact matches and partial matches
        if keyword_lower in technical_skills_set:
            validated_skills.append(keyword_lower)
        else:
            # Check for partial matches (e.g., "python" in "python developer")
            for skill in technical_skills_set:
                if skill in keyword_lower or keyword_lower in skill:
                    if len(skill) >= 3:  # Avoid very short matches
                        validated_skills.append(skill)
                        break
    
    # Remove duplicates while preserving order
    seen = set()
    unique_skills = []
    for skill in validated_skills:
        if skill not in seen:
            seen.add(skill)
            unique_skills.append(skill)
    
    return unique_skills

def validate_technical_skills_with_ai(keywords: List[str]) -> List[str]:
    """
    Use DeepSeek local model to validate and filter only technical skills from a list of keywords.
    Args:
        keywords (List[str]): List of potential keywords/skills
    Returns:
        List[str]: List of validated technical skills only
    """
    try:
        if not keywords:
            return []
        # Create prompt for DeepSeek
        prompt = f"""
        You are a technical recruiter and HR expert. Given the following list of keywords extracted from a resume or job description, identify ONLY the technical skills, programming languages, tools, frameworks, and technologies.\n\nKeywords: {', '.join(keywords)}\n\nReturn ONLY the technical skills as a comma-separated list. Do not include:\n- Soft skills (leadership, communication, etc.)\n- Generic business terms\n- Company names or locations\n- Random words or fragments\n- Non-technical tools or platforms\n\nOnly include:\n- Programming languages (Python, Java, JavaScript, etc.)\n- Frameworks and libraries (React, Django, TensorFlow, etc.)\n- Databases (MySQL, MongoDB, etc.)\n- Cloud platforms (AWS, Azure, GCP)\n- Tools and technologies (Git, Docker, Kubernetes, etc.)\n- Technical methodologies (Agile, DevOps, CI/CD)\n- Technical domains (Machine Learning, Data Science, Cybersecurity, etc.)\n\nReturn format: skill1, skill2, skill3\n"""
        from deepseek_local import generate_with_deepseek
        result = generate_with_deepseek(prompt, max_new_tokens=200, temperature=0.1)
        result = result.strip()
        technical_skills = []
        for skill in result.split(','):
            skill = skill.strip()
            if skill:
                technical_skills.append(skill)
        return technical_skills
    except Exception as e:
        print(f"Error validating technical skills with DeepSeek: {e}")
        return []

# Synonym/alias mapping for canonicalization
_SKILL_SYNONYMS = {
    'r programming': 'r',
    'gcp': 'google cloud',
    'aws': 'amazon web services',
    'ml': 'machine learning',
    'ai': 'artificial intelligence',
    'tf': 'tensorflow',
    'py': 'python',
    'js': 'javascript',
    'nodejs': 'node.js',
    'postgres': 'postgresql',
    'bert model': 'bert',
    'gpt model': 'gpt',
    # Add more as needed
}

def _canonicalize_skill(skill: str) -> str:
    s = skill.strip().lower()
    return _SKILL_SYNONYMS.get(s, s)

DEBUG_SKILL_MATCHING = os.environ.get('DEBUG_SKILL_MATCHING', '0') == '1'

# Optionally use a summarization model for section text
HAS_SUMMARIZER = False
try:
    spec = importlib.util.find_spec('deepseek_local')
    if spec is not None:
        deepseek_local = importlib.util.module_from_spec(spec)
        if spec.loader is not None:
            spec.loader.exec_module(deepseek_local)  # type: ignore
            if hasattr(deepseek_local, 'summarize_text'):
                summarize_text = deepseek_local.summarize_text
                HAS_SUMMARIZER = True
        else:
            def summarize_text(text):
                return text
    else:
        def summarize_text(text):
            return text
except Exception:
    def summarize_text(text):
        return text
# summarize_text is always defined as a callable

def extract_skills_from_text(text: str, use_summarizer: bool = False) -> Set[str]:
    """
    Enhanced skill extraction with multiple strategies, always supplementing with trainingterms.json.
    Optionally uses a summarization model to condense text before extraction.
    """
    if use_summarizer and HAS_SUMMARIZER and len(text) > 300:
        text = summarize_text(text)
        if DEBUG_SKILL_MATCHING:
            print(f"[DEBUG] Summarized text: {text}")
    # Strategy 1: Keyphrase extraction
    try:
        from keyphrase_model import extract_keyphrases
        keyphrase_result = extract_keyphrases(text)
        
        if 'keyphrases' in keyphrase_result:
            potential_keywords = [kp['keyphrase'] for kp in keyphrase_result['keyphrases']]
        else:
            potential_keywords = []
            
    except Exception as e:
        print(f"Error extracting keyphrases: {e}")
        potential_keywords = []
    
    # Strategy 2: Enhanced regex patterns for technical terms
    technical_patterns = [
        r'\b(python|java|javascript|typescript|c\+\+|c#|php|ruby|go|rust|swift|kotlin|scala|r|matlab|perl|bash|shell|sql|html|css|dart)\b',
        r'\b(react|angular|vue|node\.js|express|django|flask|spring|laravel|rails|tensorflow|pytorch|scikit-learn|pandas|numpy)\b',
        r'\b(mysql|postgresql|mongodb|redis|elasticsearch|sqlite|oracle|aws|azure|gcp|docker|kubernetes|git|jenkins)\b',
        r'\b(agile|scrum|kanban|devops|ci/cd|tdd|bdd|machine learning|ai|data science|cybersecurity)\b',
        r'\b(linux|unix|windows|macos|ubuntu|centos|debian|fedora)\b',
        r'\b(microservices|api|rest|graphql|web development|mobile development|ios|android)\b',
        r'\b(blockchain|cryptography|computer vision|nlp|natural language processing|robotics|iot)\b',
        r'\b(cloud computing|serverless|lambda|ec2|s3|rds|elastic beanstalk|terraform|ansible)\b',
        r'\b(jupyter|tensorboard|mlflow|kubeflow|sagemaker|hugging face|transformers|bert|gpt)\b',
        r'\b(web scraping|selenium|playwright|data engineering|etl|data pipeline|data warehouse)\b',
        r'\b(business intelligence|data visualization|statistical analysis|a/b testing|optimization)\b',
        r'\b(neural networks|cnn|rnn|lstm|gru|transformer|reinforcement learning|distributed systems)\b',
        r'\b(authentication|authorization|oauth|jwt|ssl|tls|encryption|hashing|bcrypt|sha|aes|rsa)\b',
        r'\b(logging|monitoring|alerting|metrics|tracing|prometheus|grafana|datadog|splunk|elk)\b',
        r'\b(load testing|performance testing|jmeter|gatling|k6|artillery|locust|vegeta)\b'
    ]
    
    text_lower = text.lower()
    for pattern in technical_patterns:
        matches = re.findall(pattern, text_lower)
        potential_keywords.extend(matches)
    
    # Strategy 3: Look for common technical terms with context
    technical_terms = [
        'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask',
        'spring', 'laravel', 'rails', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
        'mysql', 'postgresql', 'mongodb', 'redis', 'aws', 'azure', 'gcp', 'docker', 'kubernetes',
        'git', 'jenkins', 'jira', 'agile', 'scrum', 'devops', 'machine learning', 'data science',
        'ai', 'artificial intelligence', 'cybersecurity', 'blockchain', 'api', 'rest', 'graphql',
        'html', 'css', 'sql', 'typescript', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin',
        'linux', 'unix', 'windows', 'macos', 'ubuntu', 'centos', 'debian', 'fedora',
        'microservices', 'serverless', 'lambda', 'ec2', 's3', 'rds', 'elastic beanstalk',
        'terraform', 'ansible', 'chef', 'puppet', 'nginx', 'apache', 'vault', 'consul',
        'jupyter', 'tensorboard', 'mlflow', 'kubeflow', 'sagemaker', 'hugging face',
        'transformers', 'bert', 'gpt', 'openai', 'langchain', 'llama', 'stable diffusion',
        'computer vision', 'opencv', 'pillow', 'scikit-image', 'image processing',
        'web scraping', 'beautiful soup', 'scrapy', 'selenium', 'playwright', 'puppeteer',
        'data engineering', 'etl', 'elt', 'data pipeline', 'data warehouse', 'data lake',
        'snowflake', 'databricks', 'airbyte', 'fivetran', 'talend', 'informatica',
        'business intelligence', 'data visualization', 'dashboard', 'reporting',
        'statistical analysis', 'hypothesis testing', 'a/b testing', 'experiment design',
        'monte carlo', 'bayesian statistics', 'time series analysis', 'forecasting',
        'recommendation systems', 'search algorithms', 'optimization', 'linear programming',
        'genetic algorithms', 'neural networks', 'cnn', 'rnn', 'lstm', 'gru', 'transformer',
        'attention mechanism', 'reinforcement learning', 'q-learning', 'deep q-network',
        'policy gradient', 'actor-critic', 'multi-agent systems', 'game theory',
        'distributed systems', 'microservices architecture', 'event-driven architecture',
        'message queues', 'pub/sub', 'event sourcing', 'cqrs', 'domain-driven design',
        'clean architecture', 'hexagonal architecture', 'layered architecture',
        'monolithic', 'soa', 'service-oriented architecture', 'api gateway', 'load balancer',
        'reverse proxy', 'cdn', 'content delivery network', 'caching', 'redis cache',
        'memcached', 'varnish', 'nginx cache', 'database optimization', 'query optimization',
        'indexing', 'partitioning', 'sharding', 'replication', 'backup', 'disaster recovery',
        'high availability', 'fault tolerance', 'circuit breaker', 'bulkhead pattern',
        'retry pattern', 'timeout', 'rate limiting', 'throttling', 'authentication',
        'authorization', 'oauth', 'jwt', 'saml', 'ldap', 'active directory', 'kerberos',
        'ssl', 'tls', 'https', 'certificates', 'public key infrastructure', 'pki',
        'encryption', 'hashing', 'bcrypt', 'argon2', 'sha', 'md5', 'aes', 'rsa', 'ecc',
        'elliptic curve cryptography', 'zero-knowledge proofs', 'homomorphic encryption',
        'secure multi-party computation', 'privacy-preserving', 'gdpr', 'data privacy',
        'compliance', 'audit', 'logging', 'monitoring', 'alerting', 'metrics', 'tracing',
        'distributed tracing', 'jaeger', 'zipkin', 'opentelemetry', 'prometheus', 'grafana',
        'datadog', 'new relic', 'splunk', 'elk', 'elasticsearch', 'logstash', 'kibana',
        'fluentd', 'filebeat', 'metricbeat', 'heartbeat', 'auditbeat', 'packetbeat',
        'apm', 'application performance monitoring', 'rum', 'real user monitoring',
        'synthetic monitoring', 'uptime monitoring', 'health checks', 'load testing',
        'stress testing', 'performance testing', 'jmeter', 'gatling', 'k6', 'artillery',
        'locust', 'vegeta', 'wrk', 'ab', 'apache benchmark', 'siege', 'hey', 'bombardier'
    ]
    
    for term in technical_terms:
        if term in text_lower:
            potential_keywords.append(term)
    
    # Strategy 4: Supplement with trainingterms.json
    for term in _TRAINING_TERMS_SET:
        if term in text_lower:
            potential_keywords.append(term)
    
    # Remove duplicates and clean up, canonicalize
    potential_keywords = list(set([_canonicalize_skill(kw) for kw in potential_keywords if kw.strip()]))
    validated_skills = validate_technical_skills_fallback(potential_keywords)
    result = set([_canonicalize_skill(s) for s in validated_skills])
    if DEBUG_SKILL_MATCHING:
        print(f"[DEBUG] Extracted skills from text: {result}")
    return result

def extract_and_canonicalize_skills(text: str, use_summarizer: bool = False) -> Tuple[Set[str], Set[str]]:
    """
    Extract skills from text and canonicalize them.
    Returns both raw and canonicalized sets.
    """
    raw_skills = extract_skills_from_text(text, use_summarizer=use_summarizer)
    canonical_skills = set(_canonicalize_skill(s) for s in raw_skills)
    return raw_skills, canonical_skills

def extract_education_and_certifications(text: str) -> Dict[str, List[str]]:
    """
    Extract education degrees and certifications from text.
    
    Args:
        text (str): Input text to extract education and certifications from
        
    Returns:
        Dict[str, List[str]]: Dictionary with 'education' and 'certifications' lists
    """
    education_keywords = [
        'bachelor', 'master', 'phd', 'doctorate', 'associate', 'diploma', 'degree',
        'computer science', 'engineering', 'mathematics', 'statistics', 'physics',
        'chemistry', 'biology', 'economics', 'business', 'finance', 'accounting',
        'information technology', 'software engineering', 'data science', 'ai',
        'artificial intelligence', 'machine learning', 'cybersecurity', 'network',
        'systems', 'management', 'administration', 'marketing', 'communications'
    ]
    
    certification_keywords = [
        'certified', 'certification', 'certificate', 'aws certified', 'azure certified',
        'google certified', 'cisco', 'comptia', 'pmp', 'scrum master', 'product owner',
        'safe', 'itil', 'cobit', 'iso', 'six sigma', 'lean', 'agile', 'devops',
        'kubernetes', 'docker', 'terraform', 'ansible', 'jenkins', 'gitlab',
        'oracle', 'microsoft', 'ibm', 'salesforce', 'adobe', 'autodesk'
    ]
    
    text_lower = text.lower()
    
    # Extract education
    education = []
    for keyword in education_keywords:
        if keyword in text_lower:
            # Find the context around the keyword
            pattern = rf'\b[^.]*{keyword}[^.]*\.'
            matches = re.findall(pattern, text_lower)
            education.extend(matches)
    
    # Extract certifications
    certifications = []
    for keyword in certification_keywords:
        if keyword in text_lower:
            # Find the context around the keyword
            pattern = rf'\b[^.]*{keyword}[^.]*\.'
            matches = re.findall(pattern, text_lower)
            certifications.extend(matches)
    
    return {
        'education': list(set(education)),
        'certifications': list(set(certifications))
    }

def calculate_experience_relevance(resume_text: str, jd_text: str) -> float:
    """
    Enhanced experience relevance calculation using multiple factors.
    
    Args:
        resume_text (str): Resume text
        jd_text (str): Job description text
        
    Returns:
        float: Experience relevance score (0-1)
    """
    try:
        # Strategy 1: Try keyphrase extraction first
        try:
            from keyphrase_model import extract_keyphrases
            
            # Extract keyphrases from both texts
            resume_keyphrases = extract_keyphrases(resume_text)
            jd_keyphrases = extract_keyphrases(jd_text)
            
            if ('keyphrases' in resume_keyphrases and 'keyphrases' in jd_keyphrases and 
                resume_keyphrases['keyphrases'] and jd_keyphrases['keyphrases']):
                
                resume_kps = set([kp['keyphrase'].lower() for kp in resume_keyphrases['keyphrases']])
                jd_kps = set([kp['keyphrase'].lower() for kp in jd_keyphrases['keyphrases']])
                
                # Calculate overlap
                if jd_kps:
                    overlap = len(resume_kps.intersection(jd_kps))
                    base_score = overlap / len(jd_kps)
                else:
                    base_score = 0.0
            else:
                # Fallback to skill extraction
                base_score = 0.0
                
        except Exception as e:
            print(f"Keyphrase extraction failed, using fallback: {e}")
            base_score = 0.0
        
        # Strategy 2: Fallback to skill-based matching if keyphrase extraction failed
        if base_score == 0.0:
            resume_skills = extract_skills_from_text(resume_text)
            jd_skills = extract_skills_from_text(jd_text)
            
            if jd_skills:
                skill_overlap = len(resume_skills.intersection(jd_skills))
                base_score = skill_overlap / len(jd_skills)
            else:
                base_score = 0.0
        
        # Additional factors
        # 1. Years of experience mentioned
        experience_years_resume = re.findall(r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s*)?experience', resume_text.lower())
        experience_years_jd = re.findall(r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s*)?experience', jd_text.lower())
        
        if experience_years_resume and experience_years_jd:
            resume_years = max([int(y) for y in experience_years_resume])
            jd_years = max([int(y) for y in experience_years_jd])
            
            if resume_years >= jd_years:
                experience_bonus = 0.1
            else:
                experience_bonus = max(0, (resume_years / jd_years) * 0.1)
        else:
            experience_bonus = 0.0
        
        # 2. Industry/domain relevance
        industry_keywords = [
            'fintech', 'healthcare', 'ecommerce', 'retail', 'manufacturing', 'logistics',
            'education', 'government', 'nonprofit', 'startup', 'enterprise', 'saas',
            'banking', 'insurance', 'real estate', 'media', 'entertainment', 'gaming',
            'automotive', 'aerospace', 'energy', 'telecommunications', 'consulting'
        ]
        
        resume_industries = [kw for kw in industry_keywords if kw in resume_text.lower()]
        jd_industries = [kw for kw in industry_keywords if kw in jd_text.lower()]
        
        if jd_industries and resume_industries:
            industry_overlap = len(set(resume_industries).intersection(set(jd_industries)))
            industry_bonus = (industry_overlap / len(jd_industries)) * 0.05
        else:
            industry_bonus = 0.0
        
        # 3. Role/title relevance
        role_keywords = [
            'developer', 'engineer', 'architect', 'manager', 'lead', 'senior', 'junior',
            'full stack', 'frontend', 'backend', 'devops', 'data', 'ml', 'ai', 'security',
            'qa', 'test', 'analyst', 'consultant', 'specialist', 'coordinator'
        ]
        
        resume_roles = [kw for kw in role_keywords if kw in resume_text.lower()]
        jd_roles = [kw for kw in role_keywords if kw in jd_text.lower()]
        
        if jd_roles and resume_roles:
            role_overlap = len(set(resume_roles).intersection(set(jd_roles)))
            role_bonus = (role_overlap / len(jd_roles)) * 0.05
        else:
            role_bonus = 0.0
        
        # 4. Action verb matching (experience-specific)
        action_verbs = [
            'developed', 'implemented', 'designed', 'built', 'created', 'managed', 'led',
            'coordinated', 'analyzed', 'optimized', 'improved', 'increased', 'decreased',
            'maintained', 'supported', 'troubleshot', 'debugged', 'tested', 'deployed',
            'configured', 'integrated', 'automated', 'scaled', 'monitored', 'secured',
            'architected', 'delivered', 'launched', 'migrated', 'upgraded', 'refactored'
        ]
        
        resume_verbs = [verb for verb in action_verbs if verb in resume_text.lower()]
        jd_verbs = [verb for verb in action_verbs if verb in jd_text.lower()]
        
        if jd_verbs and resume_verbs:
            verb_overlap = len(set(resume_verbs).intersection(set(jd_verbs)))
            verb_bonus = (verb_overlap / len(jd_verbs)) * 0.05
        else:
            verb_bonus = 0.0
        
        final_score = min(1.0, base_score + experience_bonus + industry_bonus + role_bonus + verb_bonus)
        return final_score
        
    except Exception as e:
        print(f"Error calculating experience relevance: {e}")
        return 0.0

def calculate_phrasing_match(resume_text: str, jd_text: str) -> float:
    """
    Enhanced phrasing match calculation using sentence-level analysis.
    
    Args:
        resume_text (str): Resume text
        jd_text (str): Job description text
        
    Returns:
        float: Phrasing match score (0-1)
    """
    try:
        # Split into sentences
        resume_sentences = [s.strip() for s in re.split(r'[.!?]+', resume_text) if s.strip() and len(s.strip()) > 10]
        jd_sentences = [s.strip() for s in re.split(r'[.!?]+', jd_text) if s.strip() and len(s.strip()) > 10]
        
        if not resume_sentences or not jd_sentences:
            return 0.0
        
        # Calculate similarity using embeddings
        similarity_result = compute_similarity(resume_sentences, jd_sentences)
        
        if 'error' in similarity_result:
            return 0.0
        
        # Get average similarity
        avg_similarity = similarity_result.get('average_similarity', 0.0)
        
        # Additional factors
        # 1. Action verb matching
        action_verbs = [
            'developed', 'implemented', 'designed', 'built', 'created', 'managed', 'led',
            'coordinated', 'analyzed', 'optimized', 'improved', 'increased', 'decreased',
            'maintained', 'supported', 'troubleshot', 'debugged', 'tested', 'deployed',
            'configured', 'integrated', 'automated', 'scaled', 'monitored', 'secured'
        ]
        
        resume_verbs = [verb for verb in action_verbs if verb in resume_text.lower()]
        jd_verbs = [verb for verb in action_verbs if verb in jd_text.lower()]
        
        if jd_verbs and resume_verbs:
            verb_overlap = len(set(resume_verbs).intersection(set(jd_verbs)))
            verb_bonus = (verb_overlap / len(jd_verbs)) * 0.1
        else:
            verb_bonus = 0.0
        
        # 2. Technical terminology consistency
        technical_terms = [
            'api', 'database', 'framework', 'library', 'algorithm', 'architecture',
            'protocol', 'interface', 'service', 'component', 'module', 'system',
            'platform', 'infrastructure', 'pipeline', 'workflow', 'process', 'methodology'
        ]
        
        resume_terms = [term for term in technical_terms if term in resume_text.lower()]
        jd_terms = [term for term in technical_terms if term in jd_text.lower()]
        
        if jd_terms and resume_terms:
            term_overlap = len(set(resume_terms).intersection(set(jd_terms)))
            term_bonus = (term_overlap / len(jd_terms)) * 0.05
        else:
            term_bonus = 0.0
        
        final_score = min(1.0, avg_similarity + verb_bonus + term_bonus)
        return final_score
        
    except Exception as e:
        print(f"Error calculating phrasing match: {e}")
        return 0.0

def compute_similarity(resume_sentences: List[str], jd_sentences: List[str]) -> dict:
    """
    Compute similarity between resume and job description sentences.
    
    Args:
        resume_sentences (List[str]): List of resume bullet points/sentences
        jd_sentences (List[str]): List of job description sentences
        
    Returns:
        dict: Dictionary containing similarity scores and analysis
    """
    try:
        if not resume_sentences or not jd_sentences:
            return {
                'error': 'Empty input provided',
                'similarity_scores': [],
                'average_similarity': 0.0,
                'matched_sentences': [],
                'unmatched_sentences': []
            }
        
        # Get embeddings for all sentences
        resume_embeddings = []
        for sentence in resume_sentences:
            embedding = get_single_embedding(sentence)
            if embedding:
                resume_embeddings.append(embedding)
        
        jd_embeddings = []
        for sentence in jd_sentences:
            embedding = get_single_embedding(sentence)
            if embedding:
                jd_embeddings.append(embedding)
        
        if not resume_embeddings or not jd_embeddings:
            return {
                'error': 'Failed to generate embeddings',
                'similarity_scores': [],
                'average_similarity': 0.0,
                'matched_sentences': [],
                'unmatched_sentences': []
            }
        
        # Convert to numpy arrays
        resume_embeddings = np.array(resume_embeddings)
        jd_embeddings = np.array(jd_embeddings)
        
        # Compute cosine similarity matrix
        similarity_matrix = cosine_similarity(resume_embeddings, jd_embeddings)
        
        # For each resume sentence, find the best matching JD sentence
        similarity_scores = []
        matched_sentences = []
        unmatched_sentences = []
        
        for i, resume_sentence in enumerate(resume_sentences):
            if i < len(similarity_matrix):
                # Get the maximum similarity score for this resume sentence
                max_similarity = np.max(similarity_matrix[i])
                best_jd_index = np.argmax(similarity_matrix[i])
                
                similarity_scores.append({
                    'resume_sentence': resume_sentence,
                    'jd_sentence': jd_sentences[best_jd_index] if best_jd_index < len(jd_sentences) else '',
                    'similarity_score': float(max_similarity),
                    'is_matched': max_similarity > 0.5  # Threshold for matching
                })
                
                if max_similarity > 0.5:
                    matched_sentences.append({
                        'resume_sentence': resume_sentence,
                        'jd_sentence': jd_sentences[best_jd_index] if best_jd_index < len(jd_sentences) else '',
                        'similarity_score': float(max_similarity)
                    })
                else:
                    unmatched_sentences.append({
                        'resume_sentence': resume_sentence,
                        'best_match': jd_sentences[best_jd_index] if best_jd_index < len(jd_sentences) else '',
                        'similarity_score': float(max_similarity)
                    })
        
        # Calculate average similarity
        if similarity_scores:
            average_similarity = np.mean([score['similarity_score'] for score in similarity_scores])
        else:
            average_similarity = 0.0
        
        return {
            'similarity_scores': similarity_scores,
            'average_similarity': float(average_similarity),
            'matched_sentences': matched_sentences,
            'unmatched_sentences': unmatched_sentences,
            'match_percentage': len(matched_sentences) / len(similarity_scores) * 100 if similarity_scores else 0.0
        }
        
    except Exception as e:
        return {
            'error': str(e),
            'similarity_scores': [],
            'average_similarity': 0.0,
            'matched_sentences': [],
            'unmatched_sentences': []
        }

def calculate_ats_score(resume_text: str, jd_text: str) -> dict:
    """
    Enhanced ATS score calculation using weighted model with additional factors.
    
    Args:
        resume_text (str): Resume text
        jd_text (str): Job description text
        
    Returns:
        dict: ATS score breakdown and analysis
    """
    try:
        from ner_model import extract_entities
        from keyphrase_model import extract_keyphrases
        
        # Extract entities and keyphrases
        resume_entities = extract_entities(resume_text)
        jd_entities = extract_entities(jd_text)
        resume_keyphrases = extract_keyphrases(resume_text)
        jd_keyphrases = extract_keyphrases(jd_text)
        
        # Calculate skills match (35%)
        skills_score = 0.0
        resume_skills = extract_skills_from_text(resume_text)
        jd_skills = extract_skills_from_text(jd_text)
        
        if jd_skills:
            skills_score = len(resume_skills.intersection(jd_skills)) / len(jd_skills)
        
        # Calculate experience relevance (35%)
        experience_score = calculate_experience_relevance(resume_text, jd_text)
        
        # Calculate phrasing match (20%)
        phrasing_score = calculate_phrasing_match(resume_text, jd_text)
        
        # Calculate education and certifications (10%)
        education_score = 0.0
        resume_education = extract_education_and_certifications(resume_text)
        jd_education = extract_education_and_certifications(jd_text)
        
        # Check for education requirements
        if jd_education['education']:
            education_overlap = len(set(resume_education['education']).intersection(set(jd_education['education'])))
            education_score = min(1.0, education_overlap / len(jd_education['education']))
        
        # Check for certification requirements
        certification_score = 0.0
        if jd_education['certifications']:
            cert_overlap = len(set(resume_education['certifications']).intersection(set(jd_education['certifications'])))
            certification_score = min(1.0, cert_overlap / len(jd_education['certifications']))
        
        # Combined education/certification score
        education_cert_score = (education_score + certification_score) / 2
        
        # Calculate weighted ATS score
        ats_score = (skills_score * 0.35) + (experience_score * 0.35) + (phrasing_score * 0.20) + (education_cert_score * 0.10)
        
        # Additional insights
        resume_sentences = [s.strip() for s in re.split(r'[.!?]+', resume_text) if s.strip() and len(s.strip()) > 10]
        jd_sentences = [s.strip() for s in re.split(r'[.!?]+', jd_text) if s.strip() and len(s.strip()) > 10]
        
        similarity_analysis = {}
        if resume_sentences and jd_sentences:
            similarity_analysis = compute_similarity(resume_sentences, jd_sentences)
        
        # Section-to-JD matching analysis
        section_matching = calculate_section_to_jd_matching(resume_text, jd_text)
        
        return {
            'ats_score': float(ats_score * 100),  # Convert to percentage
            'breakdown': {
                'skills_match': float(skills_score * 100),
                'experience_relevance': float(experience_score * 100),
                'phrasing_match': float(phrasing_score * 100),
                'education_certifications': float(education_cert_score * 100)
            },
            'analysis': {
                'resume_entities': resume_entities,
                'jd_entities': jd_entities,
                'resume_keyphrases': resume_keyphrases,
                'jd_keyphrases': jd_keyphrases,
                'similarity_analysis': similarity_analysis,
                'section_matching': section_matching,
                'extracted_skills': {
                    'resume_skills': list(resume_skills),
                    'job_skills': list(jd_skills),
                    'matching_skills': list(resume_skills.intersection(jd_skills)),
                    'missing_skills': list(jd_skills - resume_skills),
                    'skills_coverage': len(resume_skills.intersection(jd_skills)) / len(jd_skills) * 100 if jd_skills else 0
                },
                'education_certifications': {
                    'resume_education': resume_education['education'],
                    'resume_certifications': resume_education['certifications'],
                    'job_education': jd_education['education'],
                    'job_certifications': jd_education['certifications'],
                    'education_match': education_score * 100,
                    'certification_match': certification_score * 100
                },
                'recommendations': generate_ats_recommendations(
                    skills_score, experience_score, phrasing_score, education_cert_score,
                    resume_skills, jd_skills, resume_education, jd_education
                )
            }
        }
        
    except Exception as e:
        return {
            'error': str(e),
            'ats_score': 0.0,
            'breakdown': {
                'skills_match': 0.0,
                'experience_relevance': 0.0,
                'phrasing_match': 0.0,
                'education_certifications': 0.0
            },
            'analysis': {}
        }

def generate_ats_recommendations(
    skills_score: float, 
    experience_score: float, 
    phrasing_score: float, 
    education_score: float,
    resume_skills: Set[str], 
    jd_skills: Set[str],
    resume_education: Dict[str, List[str]], 
    jd_education: Dict[str, List[str]]
) -> List[str]:
    """
    Generate actionable recommendations to improve ATS score.
    
    Args:
        skills_score (float): Skills match score
        experience_score (float): Experience relevance score
        phrasing_score (float): Phrasing match score
        education_score (float): Education/certification score
        resume_skills (Set[str]): Skills found in resume
        jd_skills (Set[str]): Skills required in job description
        resume_education (Dict): Education/certifications in resume
        jd_education (Dict): Education/certifications required in job description
        
    Returns:
        List[str]: List of recommendations
    """
    recommendations = []
    
    # Skills recommendations
    if skills_score < 0.7:
        missing_skills = jd_skills - resume_skills
        if missing_skills:
            top_missing = list(missing_skills)[:5]  # Top 5 missing skills
            recommendations.append(f"Add missing skills: {', '.join(top_missing)}")
        recommendations.append("Consider adding more technical skills relevant to the position")
    
    # Experience recommendations
    if experience_score < 0.6:
        recommendations.append("Highlight relevant work experience that matches the job requirements")
        recommendations.append("Use industry-specific keywords from the job description")
        recommendations.append("Quantify achievements with metrics and numbers")
    
    # Phrasing recommendations
    if phrasing_score < 0.5:
        recommendations.append("Use action verbs that match the job description")
        recommendations.append("Incorporate key phrases and terminology from the job posting")
        recommendations.append("Ensure resume language aligns with company culture and industry standards")
    
    # Education recommendations
    if education_score < 0.5:
        if jd_education['education']:
            recommendations.append(f"Consider highlighting relevant education: {', '.join(jd_education['education'][:3])}")
        if jd_education['certifications']:
            recommendations.append(f"Consider obtaining relevant certifications: {', '.join(jd_education['certifications'][:3])}")
    
    # General recommendations
    if len(recommendations) == 0:
        recommendations.append("Great match! Your resume aligns well with the job requirements")
    else:
        recommendations.append("Use specific keywords from the job description throughout your resume")
        recommendations.append("Ensure your resume is ATS-friendly with clear formatting and standard fonts")
    
    return recommendations

def generate_section_recommendations(section_name: str, score: float, missing_skills: Set[str]) -> List[str]:
    """
    Generate precise, actionable recommendations for each section.
    """
    recommendations = []
    
    if section_name == 'summary':
        if score < 0.3:
            recommendations.append("• Rewrite your professional summary to prominently feature key technical skills and achievements")
            if missing_skills:
                recommendations.append(f"• Include {', '.join(list(missing_skills)[:3])} in your summary to immediately catch ATS attention")
        elif score < 0.6:
            recommendations.append("• Strengthen your summary by adding specific technical accomplishments and quantifiable results")
        else:
            recommendations.append("• Your summary is well-aligned with the job requirements")
    
    elif section_name == 'skills':
        if missing_skills:
            recommendations.append(f"• Add these missing technical skills: {', '.join(sorted(missing_skills))}")
            recommendations.append("• Consider grouping skills by category (Programming Languages, Tools, Frameworks, etc.)")
        else:
            recommendations.append("• Excellent skills coverage! Consider adding proficiency levels (Beginner, Intermediate, Expert)")
    
    elif section_name == 'experience':
        if score < 0.4:
            recommendations.append("• Rewrite experience bullets to highlight relevant technical skills and achievements")
            if missing_skills:
                recommendations.append(f"• Incorporate {', '.join(list(missing_skills)[:3])} into your experience descriptions")
        elif score < 0.7:
            recommendations.append("• Add more quantifiable results and technical achievements to your experience bullets")
        else:
            recommendations.append("• Your experience section demonstrates strong alignment with the role")
    
    elif section_name == 'projects':
        if score < 0.4:
            recommendations.append("• Add or enhance projects that showcase the required technical skills")
            if missing_skills:
                recommendations.append(f"• Create projects demonstrating {', '.join(list(missing_skills)[:3])}")
        elif score < 0.7:
            recommendations.append("• Enhance project descriptions with technical details and outcomes")
        else:
            recommendations.append("• Your projects effectively demonstrate relevant technical expertise")
    
    elif section_name == 'education':
        if score < 0.3:
            recommendations.append("• Highlight relevant coursework, certifications, or training related to the role")
            if missing_skills:
                recommendations.append(f"• Mention any education or training related to {', '.join(list(missing_skills)[:2])}")
        else:
            recommendations.append("• Your education background supports the role requirements")
    
    return recommendations

def generate_section_rewrites(section_name: str, section_content: Any, missing_skills: Set[str], jd_skills: Set[str]) -> Dict[str, Any]:
    """
    Generate section-wise rewritten content that incorporates missing skills naturally.
    Returns both improved bullets and specific skill integration suggestions.
    """
    rewrites = {
        'improved_content': [],
        'skill_integration': [],
        'ats_compliance_score': 0.0
    }
    
    if not missing_skills:
        rewrites['ats_compliance_score'] = 1.0
        return rewrites
    
    if section_name == 'summary':
        # Generate improved summary that incorporates missing skills
        if isinstance(section_content, str) and section_content:
            base_summary = section_content
            skill_list = ', '.join(sorted(missing_skills)[:5])  # Top 5 missing skills
            improved_summary = f"{base_summary} Skilled in {skill_list} with proven track record of delivering high-quality solutions."
            rewrites['improved_content'].append(improved_summary)
            rewrites['skill_integration'].append(f"Integrated missing skills: {skill_list}")
    
    elif section_name == 'skills':
        # Add missing skills to skills section
        if isinstance(section_content, list):
            current_skills = set(section_content)
            new_skills = list(missing_skills - current_skills)
            if new_skills:
                all_skills = list(current_skills) + new_skills
                rewrites['improved_content'] = all_skills
                rewrites['skill_integration'].append(f"Added skills: {', '.join(new_skills)}")
    
    elif section_name in ['experience', 'projects']:
        # Generate improved bullets that incorporate missing skills
        if isinstance(section_content, list):
            for i, bullet in enumerate(section_content):
                if bullet and len(bullet.strip()) > 10:
                    # Find the best missing skill to integrate
                    best_skill = None
                    for skill in missing_skills:
                        if skill.lower() not in bullet.lower():
                            best_skill = skill
                            break
                    
                    if best_skill:
                        # Create improved bullet that naturally incorporates the skill
                        improved_bullet = f"{bullet} Utilized {best_skill} to enhance project efficiency and deliver optimal results."
                        rewrites['improved_content'].append(improved_bullet)
                        rewrites['skill_integration'].append(f"Bullet {i+1}: Integrated {best_skill}")
                    else:
                        rewrites['improved_content'].append(bullet)
                else:
                    rewrites['improved_content'].append(bullet)
    
    elif section_name == 'education':
        # Add relevant certifications or training for missing skills
        if isinstance(section_content, list):
            rewrites['improved_content'] = list(section_content)
            for skill in missing_skills:
                cert_suggestion = f"Certification in {skill} (recommended for role alignment)"
                rewrites['skill_integration'].append(cert_suggestion)
    
    # Calculate ATS compliance score
    total_skills = len(jd_skills)
    covered_skills = total_skills - len(missing_skills)
    rewrites['ats_compliance_score'] = covered_skills / total_skills if total_skills > 0 else 1.0
    
    return rewrites

def calculate_section_to_jd_matching(resume_text: str, jd_text: str) -> dict:
    """
    Calculate how well each resume section matches the job description with improved contextual analysis.
    Now ensures each section only suggests skills truly missing from that section, not globally missing.
    """
    from resume_parser import ResumeParser
    parser = ResumeParser()
    parsed_resume = parser.parse_resume(resume_text)
    
    # Extract JD skills once
    jd_summary = summarize_text(jd_text) if HAS_SUMMARIZER else jd_text
    jd_raw_skills, jd_skills = extract_and_canonicalize_skills(jd_summary, use_summarizer=False)
    
    # Track skills found across all sections to avoid global duplication
    all_resume_skills = set()
    section_analysis = {}
    
    # First pass: collect all skills from all sections
    for section_name, section_content in parsed_resume.items():
        if not section_content:
            continue
            
        section_skills = extract_section_skills(section_name, section_content)
        all_resume_skills.update(section_skills)
    
    # Second pass: analyze each section with contextual awareness
    for section_name, section_content in parsed_resume.items():
        if not section_content:
            # Empty section - suggest skills that are missing from the entire resume
            section_analysis[section_name] = {
                'score': 0.0,
                'matched_skills': [],
                'missing_skills': sorted(jd_skills - all_resume_skills),
                'coverage': 0.0,
                'recommendations': generate_contextual_section_recommendations(section_name, 0.0, jd_skills - all_resume_skills, all_resume_skills),
                'rewrites': generate_contextual_section_rewrites(section_name, section_content, jd_skills - all_resume_skills, jd_skills, all_resume_skills)
            }
            continue
        
        # Extract skills specific to this section
        section_skills = extract_section_skills(section_name, section_content)
        
        # Calculate section-specific matches and missing skills
        section_matched = section_skills & jd_skills
        section_missing = jd_skills - section_skills
        
        # Calculate skills that are missing from this section but present in other sections
        skills_in_other_sections = all_resume_skills - section_skills
        truly_missing_from_section = section_missing - skills_in_other_sections
        
        # Calculate section score based on its own skills
        section_score = len(section_matched) / len(jd_skills) if jd_skills else 0.0
        
        if DEBUG_SKILL_MATCHING:
            print(f"Section: {section_name}")
            print(f"  Section skills: {sorted(section_skills)}")
            print(f"  Skills in other sections: {sorted(skills_in_other_sections)}")
            print(f"  Section matched: {sorted(section_matched)}")
            print(f"  Section missing: {sorted(section_missing)}")
            print(f"  Truly missing from section: {sorted(truly_missing_from_section)}")
        
        # Generate contextual recommendations and rewrites
        recommendations = generate_contextual_section_recommendations(
            section_name, section_score, truly_missing_from_section, all_resume_skills
        )
        
        rewrites = generate_contextual_section_rewrites(
            section_name, section_content, truly_missing_from_section, jd_skills, all_resume_skills
        )
        
        section_analysis[section_name] = {
            'score': section_score,
            'matched_skills': sorted(section_matched),
            'missing_skills': sorted(truly_missing_from_section),  # Only skills truly missing from this section
            'coverage': section_score,
            'recommendations': recommendations,
            'rewrites': rewrites,
            'section_skills': sorted(section_skills),  # Skills found in this section
            'skills_in_other_sections': sorted(skills_in_other_sections)  # Skills found elsewhere
        }
    
    # Calculate overall ATS score
    overall_score = 0.0
    if section_analysis:
        section_scores = [section['score'] for section in section_analysis.values()]
        overall_score = sum(section_scores) / len(section_scores)
    
    # Collect skills that are truly missing from the entire resume
    all_missing_skills = jd_skills - all_resume_skills
    
    # Generate overall recommendations
    overall_recommendations = []
    if overall_score < 0.5:
        overall_recommendations.append("Resume needs significant improvement to meet job requirements")
    elif overall_score < 0.8:
        overall_recommendations.append("Resume shows good alignment but could be enhanced")
    else:
        overall_recommendations.append("Resume demonstrates strong alignment with job requirements")
    
    if all_missing_skills:
        overall_recommendations.append(f"Add missing skills: {', '.join(sorted(all_missing_skills)[:5])}")
    
    return {
        'overall_ats_score': overall_score * 100,  # Convert to percentage
        'section_analysis': section_analysis,
        'missing_skills': sorted(all_missing_skills),  # Skills missing from entire resume
        'overall_recommendations': overall_recommendations,
        'jd_skills': sorted(jd_skills),
        'resume_skills': sorted(all_resume_skills),
        'skill_coverage': len(all_resume_skills & jd_skills) / len(jd_skills) if jd_skills else 0.0
    }

def extract_section_skills(section_name: str, section_content: any) -> Set[str]:
    """
    Extract skills from a specific section using improved NLP techniques.
    Returns canonicalized skills specific to that section.
    """
    section_skills = set()
    
    if not section_content:
        return section_skills
    
    if section_name == 'skills':
        # Direct skills list - extract and canonicalize
        if isinstance(section_content, list):
            for skill in section_content:
                if skill and len(skill.strip()) > 2:
                    canonical_skill = _canonicalize_skill(skill.strip())
                    if canonical_skill:
                        section_skills.add(canonical_skill)
        elif isinstance(section_content, str):
            # Parse skills from text
            raw_skills, canon_skills = extract_and_canonicalize_skills(section_content, use_summarizer=False)
            section_skills.update(canon_skills)
    
    elif section_name in ['experience', 'projects']:
        # Extract skills from bullet points using enhanced NLP
        if isinstance(section_content, list):
            for bullet in section_content:
                if bullet and len(bullet.strip()) > 10:
                    # Use enhanced skill extraction for bullet points
                    bullet_skills = extract_skills_from_bullet_point(bullet)
                    section_skills.update(bullet_skills)
        elif isinstance(section_content, str):
            # Extract skills from text
            raw_skills, canon_skills = extract_and_canonicalize_skills(section_content, use_summarizer=False)
            section_skills.update(canon_skills)
    
    elif section_name == 'summary':
        # Extract skills from summary using context-aware extraction
        if isinstance(section_content, str):
            summary_skills = extract_skills_from_summary(section_content)
            section_skills.update(summary_skills)
    
    elif section_name == 'education':
        # Extract skills from education section (courses, certifications, etc.)
        if isinstance(section_content, list):
            for item in section_content:
                if item and len(item.strip()) > 5:
                    education_skills = extract_skills_from_education_item(item)
                    section_skills.update(education_skills)
        elif isinstance(section_content, str):
            education_skills = extract_skills_from_education_item(section_content)
            section_skills.update(education_skills)
    
    return section_skills

def extract_skills_from_bullet_point(bullet: str) -> Set[str]:
    """
    Enhanced skill extraction from bullet points using NLP and pattern matching.
    """
    skills = set()
    
    # Use existing skill extraction with summarization
    bullet_summary = summarize_text(bullet) if HAS_SUMMARIZER else bullet
    raw_skills, canon_skills = extract_and_canonicalize_skills(bullet_summary, use_summarizer=False)
    skills.update(canon_skills)
    
    # Additional pattern-based extraction for technical terms
    technical_patterns = [
        r'\b(?:using|with|via|through|implemented|developed|built|created|designed|utilized|leveraged)\s+([A-Za-z0-9+#]+(?:\s*[A-Za-z0-9+#]+)*)',
        r'\b(?:in|on|for)\s+([A-Za-z0-9+#]+(?:\s*[A-Za-z0-9+#]+)*)',
        r'\b([A-Za-z0-9+#]+(?:\s*[A-Za-z0-9+#]+)*)\s+(?:framework|library|tool|platform|technology|language)',
    ]
    
    for pattern in technical_patterns:
        matches = re.findall(pattern, bullet, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                match = ' '.join(match)
            canonical_skill = _canonicalize_skill(match.strip())
            if canonical_skill:
                skills.add(canonical_skill)
    
    return skills

def extract_skills_from_summary(summary: str) -> Set[str]:
    """
    Extract skills from summary section using context-aware analysis.
    """
    skills = set()
    
    # Use existing skill extraction
    summary_summary = summarize_text(summary) if HAS_SUMMARIZER else summary
    raw_skills, canon_skills = extract_and_canonicalize_skills(summary_summary, use_summarizer=False)
    skills.update(canon_skills)
    
    # Look for skill patterns in summary
    skill_patterns = [
        r'\b(?:skilled in|expert in|proficient in|experienced with|knowledge of)\s+([A-Za-z0-9+#,\s]+)',
        r'\b(?:specializing in|focusing on|specialized in)\s+([A-Za-z0-9+#,\s]+)',
    ]
    
    for pattern in skill_patterns:
        matches = re.findall(pattern, summary, re.IGNORECASE)
        for match in matches:
            # Split by comma and process each skill
            potential_skills = [s.strip() for s in match.split(',')]
            for skill in potential_skills:
                canonical_skill = _canonicalize_skill(skill)
                if canonical_skill:
                    skills.add(canonical_skill)
    
    return skills

def extract_skills_from_education_item(item: str) -> Set[str]:
    """
    Extract skills from education items (courses, certifications, etc.).
    """
    skills = set()
    
    # Use existing skill extraction
    raw_skills, canon_skills = extract_and_canonicalize_skills(item, use_summarizer=False)
    skills.update(canon_skills)
    
    # Look for course patterns
    course_patterns = [
        r'\b(?:course in|class in|studied|learned)\s+([A-Za-z0-9+#\s]+)',
        r'\b(?:certification in|certified in)\s+([A-Za-z0-9+#\s]+)',
        r'\b(?:training in|trained in)\s+([A-Za-z0-9+#\s]+)',
    ]
    
    for pattern in course_patterns:
        matches = re.findall(pattern, item, re.IGNORECASE)
        for match in matches:
            canonical_skill = _canonicalize_skill(match.strip())
            if canonical_skill:
                skills.add(canonical_skill)
    
    return skills

def generate_contextual_section_recommendations(section_name: str, score: float, missing_skills: Set[str], all_resume_skills: Set[str]) -> List[str]:
    """
    Generate contextual recommendations for each section based on what's truly missing from that section.
    """
    recommendations = []
    
    if not missing_skills:
        if score >= 0.8:
            recommendations.append(f"• Your {section_name} section demonstrates excellent alignment with the role")
        else:
            recommendations.append(f"• Your {section_name} section shows good alignment but could be enhanced")
        return recommendations
    
    # Section-specific recommendations based on what's truly missing
    if section_name == 'summary':
        if score < 0.4:
            recommendations.append("• Rewrite your summary to highlight relevant technical skills and experience")
            if missing_skills:
                recommendations.append(f"• Mention your expertise in {', '.join(list(missing_skills)[:3])} in your summary")
        elif score < 0.7:
            recommendations.append("• Enhance your summary with more specific technical achievements")
        else:
            recommendations.append("• Your summary effectively communicates your technical expertise")
    
    elif section_name == 'skills':
        if score < 0.4:
            recommendations.append("• Add missing technical skills to your skills section")
            if missing_skills:
                recommendations.append(f"• Include: {', '.join(list(missing_skills)[:5])}")
        elif score < 0.7:
            recommendations.append("• Consider adding more specialized skills relevant to the role")
        else:
            recommendations.append("• Your skills section covers the key requirements well")
    
    elif section_name == 'experience':
        if score < 0.4:
            recommendations.append("• Rewrite experience bullets to highlight relevant technical skills and achievements")
            if missing_skills:
                recommendations.append(f"• Incorporate {', '.join(list(missing_skills)[:3])} into your experience descriptions")
        elif score < 0.7:
            recommendations.append("• Add more quantifiable results and technical achievements to your experience bullets")
        else:
            recommendations.append("• Your experience section demonstrates strong alignment with the role")
    
    elif section_name == 'projects':
        if score < 0.4:
            recommendations.append("• Add or enhance projects that showcase the required technical skills")
            if missing_skills:
                recommendations.append(f"• Create projects demonstrating {', '.join(list(missing_skills)[:3])}")
        elif score < 0.7:
            recommendations.append("• Enhance project descriptions with technical details and outcomes")
        else:
            recommendations.append("• Your projects effectively demonstrate relevant technical expertise")
    
    elif section_name == 'education':
        if score < 0.3:
            recommendations.append("• Highlight relevant coursework, certifications, or training related to the role")
            if missing_skills:
                recommendations.append(f"• Mention any education or training related to {', '.join(list(missing_skills)[:2])}")
        else:
            recommendations.append("• Your education background supports the role requirements")
    
    return recommendations

def generate_contextual_section_rewrites(section_name: str, section_content: any, missing_skills: Set[str], jd_skills: Set[str], all_resume_skills: Set[str]) -> Dict[str, any]:
    """
    Generate contextual section rewrites that only incorporate skills truly missing from that section.
    """
    rewrites = {
        'improved_content': [],
        'skill_integration': [],
        'ats_compliance_score': 0.0,
        'contextual_notes': []
    }
    
    if not missing_skills:
        rewrites['ats_compliance_score'] = 1.0
        rewrites['contextual_notes'].append(f"All required skills are already present in the {section_name} section")
        return rewrites
    
    # Calculate how many skills are missing from this specific section
    total_jd_skills = len(jd_skills)
    skills_missing_from_section = len(missing_skills)
    skills_present_in_section = total_jd_skills - skills_missing_from_section
    
    rewrites['ats_compliance_score'] = skills_present_in_section / total_jd_skills if total_jd_skills > 0 else 1.0
    
    if section_name == 'summary':
        if isinstance(section_content, str) and section_content:
            base_summary = section_content
            skill_list = ', '.join(sorted(missing_skills)[:3])  # Top 3 missing skills
            improved_summary = f"{base_summary} Skilled in {skill_list} with proven track record of delivering high-quality solutions."
            rewrites['improved_content'].append(improved_summary)
            rewrites['skill_integration'].append(f"Integrated missing skills: {skill_list}")
            rewrites['contextual_notes'].append(f"Added {len(missing_skills)} skills that were missing from summary but present in other sections")
    
    elif section_name == 'skills':
        if isinstance(section_content, list):
            current_skills = set(section_content)
            new_skills = list(missing_skills - current_skills)
            if new_skills:
                all_skills = list(current_skills) + new_skills
                rewrites['improved_content'] = all_skills
                rewrites['skill_integration'].append(f"Added skills: {', '.join(new_skills)}")
                rewrites['contextual_notes'].append(f"Added {len(new_skills)} skills that were missing from skills section")
    
    elif section_name in ['experience', 'projects']:
        if isinstance(section_content, list):
            for i, bullet in enumerate(section_content):
                if bullet and len(bullet.strip()) > 10:
                    # Find the best missing skill to integrate
                    best_skill = None
                    for skill in missing_skills:
                        if skill.lower() not in bullet.lower():
                            best_skill = skill
                            break
                    
                    if best_skill:
                        # Create improved bullet that naturally incorporates the skill
                        improved_bullet = f"{bullet} Utilized {best_skill} to enhance project efficiency and deliver optimal results."
                        rewrites['improved_content'].append(improved_bullet)
                        rewrites['skill_integration'].append(f"Bullet {i+1}: Integrated {best_skill}")
                    else:
                        rewrites['improved_content'].append(bullet)
                else:
                    rewrites['improved_content'].append(bullet)
            
            if missing_skills:
                rewrites['contextual_notes'].append(f"Integrated {len(missing_skills)} skills that were missing from {section_name} section")
    
    elif section_name == 'education':
        if isinstance(section_content, list):
            rewrites['improved_content'] = list(section_content)
            for skill in missing_skills:
                cert_suggestion = f"Certification in {skill} (recommended for role alignment)"
                rewrites['skill_integration'].append(cert_suggestion)
            
            if missing_skills:
                rewrites['contextual_notes'].append(f"Suggested {len(missing_skills)} certifications for skills missing from education section")
    
    return rewrites 