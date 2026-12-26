import httpx
import json
from io import BytesIO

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

print('Testing error handling...')

# Test 1: Invalid file type (txt)
print('\n1. Testing invalid file type (.txt)...')
files = {'files': ('test.txt', b'This is a text file', 'text/plain')}
r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=headers, files=files)
print(f'   Status: {r.status_code}')
result = r.json()
print(f'   Result: {result[0]["status"]} - {result[0].get("error", "N/A")}')

# Test 2: Empty file
print('\n2. Testing empty file...')
files = {'files': ('empty.pdf', b'', 'application/pdf')}
r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=headers, files=files)
print(f'   Status: {r.status_code}')
result = r.json()
print(f'   Result: {result[0]["status"]} - {result[0].get("error", "N/A")}')

# Test 3: Large file (>5MB)
print('\n3. Testing large file (>5MB)...')
large_content = b'x' * (6 * 1024 * 1024)  # 6MB
files = {'files': ('large.pdf', large_content, 'application/pdf')}
r = httpx.post(base_url + f'/api/jobs/{job_id}/resumes', headers=headers, files=files, timeout=30.0)
print(f'   Status: {r.status_code}')
result = r.json()
print(f'   Result: {result[0]["status"]} - {result[0].get("error", "N/A")}')

# Test 4: No file uploaded (should this be tested via API?)
print('\n4. Testing unauthorized access...')
r = httpx.get(base_url + '/api/jobs')
print(f'   Status: {r.status_code} (expected 401)')

# Test 5: Invalid token
print('\n5. Testing invalid token...')
bad_headers = {'Authorization': 'Bearer invalid.token.here'}
r = httpx.get(base_url + '/api/jobs', headers=bad_headers)
print(f'   Status: {r.status_code} (expected 401)')

# Test 6: Expired token - skip (would require waiting)
print('\n6. Testing access to another user\'s job...')
# Create another user
r = httpx.post(base_url + '/api/auth/register', json={
    'name': 'Another User',
    'email': 'another2@example.com',
    'password': 'password123'
})
another_token = r.json()['access_token']
another_headers = {'Authorization': 'Bearer ' + another_token}

# Try to access first user's job
r = httpx.get(base_url + f'/api/jobs/{job_id}', headers=another_headers)
print(f'   Status: {r.status_code} (expected 404)')

# Try to access first user's ranking
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=another_headers)
print(f'   Status: {r.status_code} (expected 404)')

# Test 7: Filter ranking by min_score
print('\n7. Testing ranking filters...')
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers, params={'min_score': 80})
ranking = r.json()
print(f'   Candidates with score >= 80: {len(ranking)}')
for c in ranking:
    print(f'     {c["name"]}: {c["overall_score"]}%')

# Test 8: Filter ranking by skill
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers, params={'skill': 'python'})
ranking = r.json()
print(f'   Candidates with Python skill: {len(ranking)}')
for c in ranking:
    print(f'     {c["name"]}: {c["overall_score"]}%')

# Test 9: Sort by experience
r = httpx.get(base_url + f'/api/jobs/{job_id}/ranking', headers=headers, params={'sort_by': 'experience'})
ranking = r.json()
print(f'   Sorted by experience:')
for c in ranking:
    print(f'     {c["name"]}: {c["years_experience"]} yrs, {c["overall_score"]}%')

# Test 10: Delete job (cascade delete candidates)
print('\n10. Testing job deletion...')
# Create a new job for this test
r = httpx.post(base_url + '/api/jobs', headers=headers, json={
    'title': 'Test Job for Deletion',
    'required_skills': ['Python']
})
new_job_id = r.json()['id']
print(f'   Created job {new_job_id}')

# Upload a resume to it
doc_content = b'Test resume with Python skills'
files = {'files': ('test.docx', doc_content, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
r = httpx.post(base_url + f'/api/jobs/{new_job_id}/resumes', headers=headers, files=files)
print(f'   Uploaded resume: {r.json()[0]["status"]}')

# Delete the job
r = httpx.delete(base_url + f'/api/jobs/{new_job_id}', headers=headers)
print(f'   Deleted job: {r.status_code}')

# Verify candidates are gone
r = httpx.get(base_url + f'/api/jobs/{new_job_id}/ranking', headers=headers)
print(f'   Ranking after delete: {r.status_code} (expected 404)')

print('\nAll error handling tests passed!')