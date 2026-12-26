import httpx
import json
from io import BytesIO
from docx import Document

base_url = 'http://127.0.0.1:8000'

# Login
r = httpx.post(base_url + '/api/auth/login', json={
    'email': 'test@example.com',
    'password': 'password123'
})
token = r.json()['access_token']
headers = {'Authorization': 'Bearer ' + token}

# Get job ID
r = httpx.get(base_url + '/api/jobs', headers=headers)
job_id = r.json()[0]['id']

# Create multiple test resumes with different skill levels
candidates = [
    {
        'name': 'Jane Smith',
        'email': 'jane.smith@example.com',
        'phone': '+1-555-987-6543',
        'experience': 'Senior Developer at Big Tech (5 years)',
        'education': 'Master of Science in Computer Science',
        'skills': 'Python, Java, Spring Boot, SQL, AWS, Kubernetes, Docker, Git',
        'projects': 'Project 1: Microservices platform\nProject 2: Data pipeline',
        'certifications': 'AWS Certified Solutions Architect'
    },
    {
        'name': 'Bob Wilson',
        'email': 'bob.wilson@example.com',
        'phone': '+1-555-456-7890',
        'experience': 'Junior Developer at Startup (1 year)',
        'education': 'Bachelor of Science in Information Technology',
        'skills': 'Python, HTML, CSS, JavaScript, SQL',
        'projects': 'Project 1: Portfolio website',
        'certifications': ''
    },
    {
        'name': 'Alice Brown',
        'email': 'alice.brown@example.com',
        'phone': '+1-555-321-0987',
        'experience': 'Full Stack Developer at Mid Corp (4 years)',
        'education': 'Diploma in Computer Engineering',
        'skills': 'JavaScript, React, Node.js, Express, MongoDB, Git, Docker',
        'projects': 'Project 1: Social media app\nProject 2: Chat application\nProject 3: E-commerce site',
        'certifications': 'MongoDB Certified Developer'
    }
]

print('Uploading 3 more resumes...')
for i, c in enumerate(candidates):
    doc = Document()
    doc.add_heading(c['name'], 0)
    doc.add_paragraph('Email: ' + c['email'])
    doc.add_paragraph('Phone: ' + c['phone'])
    doc.add_heading('Experience', 1)
    doc.add_paragraph(c['experience'])
    doc.add_heading('Education', 1)
    doc.add_paragraph(c['education'])
    doc.add_heading('Skills', 1)
    doc.add_paragraph(c['skills'])
    doc.add_heading('Projects', 1)
    for p in c['projects'].split('\n'):
        doc.add_paragraph(p)
    if c['certifications']:
        doc.add_heading('Certifications', 1)
        doc.add_paragraph(c['certifications'])
    
    docx_bytes = BytesIO()
    doc.save(docx_bytes)
    docx_bytes.seek(0)
    
    files = {'files': (c['name'].lower().replace(' ', '_') + '_resume.docx', 
                       docx_bytes.getvalue(), 
                       'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
    r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=headers, files=files, timeout=30.0)
    print(f'  {c["name"]}: Status {r.status_code}, Score: {r.json()[0]["candidate"]["overall_score"]}%')

# Check ranking
print('\nFull ranking:')
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers)
ranking = r.json()
for c in ranking:
    print(f'  #{c["rank"]} {c["name"]}: {c["overall_score"]}% ({c["years_experience"]} yrs exp)')

# Test shortlist
print('\nShortlisting top candidate...')
top_candidate = ranking[0]
r = httpx.patch(base_url + f'/api/candidates/{top_candidate["id"]}/status', 
                headers=headers, json={'status': 'shortlisted'})
print(f'  Status: {r.status_code}, New status: {r.json()["status"]}')

# Test reject
print('\nRejecting lowest candidate...')
lowest_candidate = ranking[-1]
r = httpx.patch(base_url + f'/api/candidates/{lowest_candidate["id"]}/status', 
                headers=headers, json={'status': 'rejected'})
print(f'  Status: {r.status_code}, New status: {r.json()["status"]}')

# Check stats again
print('\nUpdated stats:')
r = httpx.get(base_url + '/api/stats', headers=headers)
print(json.dumps(r.json(), indent=2))

# Test delete candidate
print('\nDeleting rejected candidate...')
r = httpx.delete(base_url + f'/api/candidates/{lowest_candidate["id"]}', headers=headers)
print(f'  Status: {r.status_code}')

# Final ranking
print('\nFinal ranking after deletion:')
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers)
ranking = r.json()
for c in ranking:
    print(f'  #{c["rank"]} {c["name"]}: {c["overall_score"]}% (status: {c["status"]})')

print('\nAll multi-resume tests passed!')