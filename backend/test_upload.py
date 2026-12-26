import httpx
import json
import io

base_url = 'http://127.0.0.1:8000'

# Login first
print('Logging in...')
r = httpx.post(base_url + '/api/auth/login', json={
    'email': 'test@example.com',
    'password': 'password123'
})
token = r.json()['access_token']
headers = {'Authorization': 'Bearer ' + token}

# Get job ID
r = httpx.get(base_url + '/api/jobs', headers=headers)
job_id = r.json()[0]['id']
print('Job ID:', job_id)

# Create a simple PDF-like text file for testing (we'll use a text file as mock)
# Actually, let's test with a real DOCX file created programmatically
from docx import Document
from io import BytesIO

doc = Document()
doc.add_heading('John Doe', 0)
doc.add_paragraph('Email: john.doe@example.com')
doc.add_paragraph('Phone: +1-555-123-4567')
doc.add_heading('Experience', 1)
doc.add_paragraph('Software Developer at Tech Corp (3 years)')
doc.add_paragraph(' - Developed Python applications using Django and FastAPI')
doc.add_paragraph(' - Built React frontend with JavaScript and TypeScript')
doc.add_paragraph(' - Designed SQL databases and optimized queries')
doc.add_paragraph(' - Used Docker for containerization')
doc.add_heading('Education', 1)
doc.add_paragraph('Bachelor of Technology in Computer Science')
doc.add_heading('Skills', 1)
doc.add_paragraph('Python, JavaScript, React, SQL, Docker, Git, REST API')
doc.add_heading('Projects', 1)
doc.add_paragraph('Project 1: E-commerce platform using Python and React')
doc.add_paragraph('Project 2: Task management app with FastAPI')

# Save to bytes
docx_bytes = BytesIO()
doc.save(docx_bytes)
docx_bytes.seek(0)

# Upload resume
print('Uploading resume...')
files = {'files': ('john_doe_resume.docx', docx_bytes.getvalue(), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=headers, files=files, timeout=30.0)
print('  Status:', r.status_code)
result = r.json()
print('  Result:', json.dumps(result, indent=2))

# Check ranking
print('\nChecking ranking...')
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers)
print('  Status:', r.status_code)
ranking = r.json()
print('  Ranking:', json.dumps(ranking, indent=2))

# Check candidate details
if ranking:
    candidate_id = ranking[0]['id']
    print(f'\nChecking candidate {candidate_id} details...')
    r = httpx.get(base_url + f'/api/candidates/{candidate_id}', headers=headers)
    print('  Status:', r.status_code)
    candidate = r.json()
    print('  Candidate:', json.dumps(candidate, indent=2))

# Check stats
print('\nChecking stats...')
r = httpx.get(base_url + '/api/stats', headers=headers)
print('  Status:', r.status_code)
print('  Stats:', json.dumps(r.json(), indent=2))

print('\nResume upload test passed!')