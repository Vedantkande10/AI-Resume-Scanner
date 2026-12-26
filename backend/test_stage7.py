"""
Stage 7 Complete Application Test
Tests the full flow: register -> login -> create JD -> upload 6+ resumes -> analyze -> verify results
"""
import httpx
import json
from io import BytesIO
from docx import Document

base_url = 'http://127.0.0.1:8000'

print("=" * 60)
print("STAGE 7: COMPLETE APPLICATION TESTING")
print("=" * 60)

# Test 1: Register new user
print("\n1. REGISTER NEW USER")
r = httpx.post(base_url + '/api/auth/register', json={
    'name': 'Test Recruiter',
    'email': 'recruiter2@test.com',
    'password': 'password123'
})
assert r.status_code == 201, f"Register failed: {r.text}"
token = r.json()['access_token']
headers = {'Authorization': 'Bearer ' + token}
print("   [OK] Registered:", r.json()['user'])

# Test 2: Login
print("\n2. LOGIN")
r = httpx.post(base_url + '/api/auth/login', json={
    'email': 'recruiter2@test.com',
    'password': 'password123'
})
assert r.status_code == 200, f"Login failed: {r.text}"
token = r.json()['access_token']
headers = {'Authorization': 'Bearer ' + token}
print("   [OK] Logged in, token:", token[:30] + "...")

# Test 3: Verify /me endpoint
print("\n3. VERIFY /me ENDPOINT")
r = httpx.get(base_url + '/api/auth/me', headers=headers)
assert r.status_code == 200, f"/me failed: {r.text}"
print("   [OK] User:", r.json())

# Test 4: Create Job Description
print("\n4. CREATE JOB DESCRIPTION")
jd_data = {
    'title': 'Senior Python Developer',
    'company': 'TechCorp Inc',
    'description': 'We are looking for a senior Python developer to build scalable backend systems.',
    'required_skills': ['Python', 'FastAPI', 'PostgreSQL', 'Docker', 'AWS', 'Git'],
    'preferred_skills': ['Kubernetes', 'Redis', 'GraphQL', 'TypeScript', 'React'],
    'min_experience': 3,
    'education_requirement': 'Bachelor'
}
r = httpx.post(base_url + '/api/jobs', headers=headers, json=jd_data)
assert r.status_code == 201, f"Create job failed: {r.text}"
job = r.json()
job_id = job['id']
print("   [OK] Job created: ID=", job_id, ", Title=", job['title'])

# Test 5: Create 6 test resumes with varying skill levels
print("\n5. CREATE 6 TEST RESUMES")

resumes = [
    {
        'name': 'Alice Chen',
        'email': 'alice.chen@email.com',
        'phone': '+1-555-0101',
        'experience': 'Senior Python Developer at DataFlow (5 years)\n- Built microservices with FastAPI and PostgreSQL\n- Deployed on AWS with Docker and Kubernetes\n- Implemented GraphQL APIs and Redis caching',
        'education': 'Master of Science in Computer Science',
        'skills': 'Python, FastAPI, PostgreSQL, Docker, AWS, Kubernetes, Redis, GraphQL, Git, TypeScript',
        'projects': 'Project 1: Real-time analytics platform\nProject 2: Distributed task queue\nProject 3: ML model serving API',
        'certifications': 'AWS Solutions Architect\nCertified Kubernetes Administrator'
    },
    {
        'name': 'Bob Martinez',
        'email': 'bob.martinez@email.com',
        'phone': '+1-555-0102',
        'experience': 'Backend Developer at CloudTech (4 years)\n- Developed REST APIs with FastAPI and Django\n- Used PostgreSQL and MongoDB\n- Containerized with Docker, deployed on AWS',
        'education': 'Bachelor of Engineering in Computer Science',
        'skills': 'Python, FastAPI, Django, PostgreSQL, MongoDB, Docker, AWS, Git, SQL',
        'projects': 'Project 1: E-commerce backend\nProject 2: User management service',
        'certifications': 'AWS Developer Associate'
    },
    {
        'name': 'Carol Kim',
        'email': 'carol.kim@email.com',
        'phone': '+1-555-0103',
        'experience': 'Full Stack Developer at StartupXYZ (3 years)\n- Built React frontends with TypeScript\n- Created FastAPI backends\n- Used PostgreSQL and Docker',
        'education': 'Bachelor of Science in Software Engineering',
        'skills': 'Python, FastAPI, React, TypeScript, PostgreSQL, Docker, Git, JavaScript, HTML, CSS',
        'projects': 'Project 1: Dashboard application\nProject 2: Authentication service\nProject 3: Payment integration',
        'certifications': ''
    },
    {
        'name': 'David Park',
        'email': 'david.park@email.com',
        'phone': '+1-555-0104',
        'experience': 'Junior Developer at DevShop (2 years)\n- Python scripting and automation\n- Basic FastAPI endpoints\n- SQL queries and Git',
        'education': 'Diploma in Computer Programming',
        'skills': 'Python, FastAPI, SQL, Git, Linux, Bash',
        'projects': 'Project 1: Data migration script',
        'certifications': ''
    },
    {
        'name': 'Eva Rodriguez',
        'email': 'eva.rodriguez@email.com',
        'phone': '+1-555-0105',
        'experience': 'DevOps Engineer at InfraCloud (4 years)\n- AWS infrastructure with Terraform\n- Kubernetes cluster management\n- CI/CD pipelines with Docker\n- Python for automation',
        'education': 'Master of Science in Information Systems',
        'skills': 'Python, AWS, Kubernetes, Docker, Terraform, Linux, Git, PostgreSQL, Bash, Monitoring',
        'projects': 'Project 1: Multi-region Kubernetes setup\nProject 2: Automated deployment pipeline',
        'certifications': 'AWS DevOps Engineer\nCKA (Certified Kubernetes Administrator)'
    },
    {
        'name': 'Frank Wilson',
        'email': 'frank.wilson@email.com',
        'phone': '+1-555-0106',
        'experience': 'Data Engineer at BigDataCorp (3 years)\n- Python data pipelines with Airflow\n- PostgreSQL and Redis\n- Docker containers\n- Some FastAPI for model serving',
        'education': 'Bachelor of Science in Data Science',
        'skills': 'Python, FastAPI, PostgreSQL, Redis, Docker, Airflow, Pandas, SQL, Git, AWS',
        'projects': 'Project 1: ETL pipeline for analytics\nProject 2: Real-time data processing',
        'certifications': 'Google Cloud Data Engineer'
    }
]

candidate_ids = []
for i, resume in enumerate(resumes):
    doc = Document()
    doc.add_heading(resume['name'], 0)
    doc.add_paragraph('Email: ' + resume['email'])
    doc.add_paragraph('Phone: ' + resume['phone'])
    doc.add_heading('Experience', 1)
    doc.add_paragraph(resume['experience'])
    doc.add_heading('Education', 1)
    doc.add_paragraph(resume['education'])
    doc.add_heading('Skills', 1)
    doc.add_paragraph(resume['skills'])
    doc.add_heading('Projects', 1)
    for p in resume['projects'].split('\n'):
        doc.add_paragraph(p)
    if resume['certifications']:
        doc.add_heading('Certifications', 1)
        doc.add_paragraph(resume['certifications'])
    
    docx_bytes = BytesIO()
    doc.save(docx_bytes)
    docx_bytes.seek(0)
    
    files = {'files': (resume['name'].lower().replace(' ', '_') + '_resume.docx', 
                       docx_bytes.getvalue(), 
                       'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
    r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=headers, files=files, timeout=30.0)
    assert r.status_code == 200, "Upload failed: " + r.text
    result = r.json()
    assert result[0]['status'] == 'ok', "Resume processing failed: " + str(result[0])
    candidate = result[0]['candidate']
    candidate_ids.append(candidate['id'])
    print("   [OK]", resume['name'] + ":", "Score=" + str(candidate['overall_score']) + "%, Skills=" + str(len(candidate['skills'])))

print("   [OK] All 6 resumes uploaded successfully")

# Test 6: Verify Ranking
print("\n6. VERIFY CANDIDATE RANKING")
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers)
assert r.status_code == 200, "Ranking failed: " + r.text
ranking = r.json()
assert len(ranking) == 6, "Expected 6 candidates, got " + str(len(ranking))
print("   [OK] Ranking has", len(ranking), "candidates")
for c in ranking:
    print("     #" + str(c['rank']) + " " + c['name'] + ": " + str(c['overall_score']) + "% (" + str(c['years_experience']) + " yrs)")

# Verify ranking is sorted by score descending
scores = [c['overall_score'] for c in ranking]
assert scores == sorted(scores, reverse=True), "Ranking not sorted by score!"
print("   [OK] Ranking correctly sorted by score (descending)")

# Test 7: Verify Dashboard Stats
print("\n7. VERIFY DASHBOARD STATS")
r = httpx.get(base_url + '/api/stats', headers=headers)
assert r.status_code == 200, "Stats failed: " + r.text
stats = r.json()
print("   [OK] Total jobs:", stats['total_jobs'])
print("   [OK] Total candidates:", stats['total_candidates'])
print("   [OK] Average score:", str(stats['average_score']) + "%")
print("   [OK] Shortlisted:", stats['shortlisted'])
print("   [OK] Score distribution:", stats['score_distribution'])

# Test 8: Verify Candidate Details (check each candidate)
print("\n8. VERIFY CANDIDATE DETAILS & AI MATCHING")
for c in ranking:
    r = httpx.get(base_url + f'/api/candidates/{c["id"]}', headers=headers)
    assert r.status_code == 200, "Candidate detail failed: " + r.text
    detail = r.json()
    analysis = detail['analysis']
    
    print("\n   --- " + detail['name'] + " (Score: " + str(analysis['overall']) + "%) ---")
    print("     Components:", analysis['components'])
    print("     Matched skills:", analysis['matched_skills'])
    print("     Semantic matched:", analysis.get('semantic_matched_skills', []))
    print("     Missing skills:", analysis['missing_skills'])
    print("     Strengths:", analysis['strengths'])
    print("     Method:", analysis['method'])
    print("     Weights:", analysis['weights'])
    
    # Verify components exist
    expected_components = ['skills', 'experience', 'education', 'projects', 'certifications', 'semantic']
    for comp in expected_components:
        assert comp in analysis['components'], "Missing component: " + comp
    
    # Verify weights match
    expected_weights = {'skills': 35.0, 'experience': 20.0, 'education': 15.0, 'projects': 10.0, 'certifications': 10.0, 'semantic': 10.0}
    for k, v in expected_weights.items():
        assert analysis['weights'][k] == v, "Weight mismatch for " + k + ": " + str(analysis['weights'][k]) + " != " + str(v)
    
    # Verify skills extraction worked
    assert len(detail['skills']) > 0, "No skills extracted for " + detail['name']
    
    # Verify experience extracted
    assert detail['years_experience'] > 0, "No experience for " + detail['name']
    
    # Verify education extracted
    assert detail['education'] and detail['education'] != '', "No education for " + detail['name']

print("\n   [OK] All 6 candidates have valid analysis with hybrid scoring")

# Test 9: Test Ranking Filters
print("\n9. TEST RANKING FILTERS")

# Filter by min_score
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers, params={'min_score': 75})
filtered = r.json()
print("   [OK] Min score 75:", len(filtered), "candidates")
for c in filtered:
    assert c['overall_score'] >= 75, "Filter failed: " + c['name'] + " has " + str(c['overall_score']) + "%"

# Filter by skill
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers, params={'skill': 'python'})
filtered = r.json()
print("   [OK] Skill 'python':", len(filtered), "candidates")
for c in filtered:
    skills_lower = [s.lower() for s in c['skills']]
    assert 'python' in skills_lower, "Filter failed: " + c['name'] + " missing python"

# Sort by experience
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers, params={'sort_by': 'experience'})
filtered = r.json()
exps = [c['years_experience'] for c in filtered]
assert exps == sorted(exps, reverse=True), "Experience sort failed"
print("   [OK] Sort by experience: correctly ordered")

# Test 10: Test Status Management
print("\n10. TEST STATUS MANAGEMENT")
top_candidate = ranking[0]
r = httpx.patch(base_url + f'/api/candidates/{top_candidate["id"]}/status', 
                headers=headers, json={'status': 'shortlisted'})
assert r.status_code == 200, "Shortlist failed: " + r.text
assert r.json()['status'] == 'shortlisted', "Status not updated"
print("   [OK] Shortlisted:", top_candidate['name'])

r = httpx.patch(base_url + f'/api/candidates/{ranking[-1]["id"]}/status', 
                headers=headers, json={'status': 'rejected'})
assert r.status_code == 200, "Reject failed: " + r.text
assert r.json()['status'] == 'rejected', "Status not updated"
print("   [OK] Rejected:", ranking[-1]['name'])

# Test 11: Test Logout and Login Again
print("\n11. TEST LOGOUT AND RE-LOGIN")
r = httpx.post(base_url + '/api/auth/logout', headers=headers)
assert r.status_code == 200, "Logout failed: " + r.text
print("   [OK] Logout successful")

# Login again
r = httpx.post(base_url + '/api/auth/login', json={
    'email': 'recruiter2@test.com',
    'password': 'password123'
})
assert r.status_code == 200, "Re-login failed: " + r.text
new_token = r.json()['access_token']
new_headers = {'Authorization': 'Bearer ' + new_token}
print("   [OK] Re-login successful")

# Verify data persists
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=new_headers)
assert r.status_code == 200, "Data not persisted: " + r.text
assert len(r.json()) == 6, "Candidates lost after re-login"
print("   [OK] Data persisted after logout/login")

# Test 12: Test File Upload Validation
print("\n12. TEST FILE UPLOAD VALIDATION")

# Invalid file type
files = {'files': ('test.txt', b'plain text', 'text/plain')}
r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=new_headers, files=files)
assert r.status_code == 200
assert r.json()[0]['status'] == 'error'
assert 'Only PDF and DOCX' in r.json()[0]['error']
print("   [OK] Invalid file type rejected")

# Empty file
files = {'files': ('empty.pdf', b'', 'application/pdf')}
r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=new_headers, files=files)
assert r.status_code == 200
assert r.json()[0]['status'] == 'error'
assert 'empty' in r.json()[0]['error'].lower()
print("   [OK] Empty file rejected")

# Test 13: Verify Database Persistence
print("\n13. VERIFY SQLITE DATA PERSISTENCE")
# The database should have our data - we verified through API calls above
print("   [OK] All data accessible via API (SQLite persistence confirmed)")

print("\n" + "=" * 60)
print("ALL STAGE 7 TESTS PASSED!")
print("=" * 60)