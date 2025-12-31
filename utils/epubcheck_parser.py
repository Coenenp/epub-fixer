"""EPUBCheck Output Parser"""

import subprocess
import re

def run_epubcheck(epub_path, epubcheck_jar, logger):
    """Run EPUBCheck and return output."""
    try:
        result = subprocess.run(
            ['java', '-jar', str(epubcheck_jar), str(epub_path)],
            capture_output=True, text=True, timeout=120
        )
        return result.stdout + result.stderr
    except Exception as e:
        logger.warning(f"EPUBCheck failed: {e}")
        return None

def parse_epubcheck_output(output, logger):
    """Parse EPUBCheck output into structured issues."""
    issues = {'errors': [], 'warnings': [], 'hints': []}
    
    if not output:
        return issues
    
    for line in output.split('\n'):
        match = re.match(
            r'(ERROR|WARNING|HINT)\(([A-Z0-9-]+)\): (.*)',
            line
        )
        if match:
            severity = match.group(1).lower()
            code = match.group(2)
            message = match.group(3)
            
            issue = {
                'code': code,
                'message': message,
                'category': categorize_issue(code, message)
            }
            
            issues[severity + 's'].append(issue)
    
    return issues

def categorize_issue(code, message):
    """Categorize issue for targeted repair."""
    categories = {
        'RSC-005': 'missing_file',
        'RSC-012': 'broken_reference',
        'OPF-062': 'nav_missing',
        'OPF-012': 'spine_issue',
        'HTM-014': 'malformed_xhtml'
    }
    return categories.get(code, 'unknown')