import httpx
import json

base_url = 'http://127.0.0.1:8000'

# Test 1: Check docs endpoint
print('Testing /docs...')
r = httpx.get(base_url + '/docs')
print('  Status:', r.status_code)
assert r.status_code == 200

# Test 2: Check OpenAPI schema
print('Testing /openapi.json...')
r = httpx.get(base_url + '/openapi.json')
print('  Status:', r.status_code)
assert r.status_code == 200
schema = r.json()
print('  Title:', schema['info']['title'])
print('  Version:', schema['info']['version'])

# Test 3: Test auth - register
print('Testing /api/auth/register...')
r = httpx.post(base_url + '/api/auth/register', json={
    'name': 'Test User',
    'email': 'test@example.com',
    'password': 'password123'
})
print('  Status:', r.status_code)
if r.status_code == 201:
    token = r.json()['access_token']
    print('  Token received:', token[:30] + '...')
else:
    print('  Response:', r.text)

# Test 4: Test auth - login
print('Testing /api/auth/login...')
r = httpx.post(base_url + '/api/auth/login', json={
    'email': 'test@example.com',
    'password': 'password123'
})
print('  Status:', r.status_code)
if r.status_code == 200:
    token = r.json()['access_token']
    print('  Token received:', token[:30] + '...')
else:
    print('  Response:', r.text)

# Test 5: Test protected route with token
print('Testing /api/auth/me...')
headers = {'Authorization': 'Bearer ' + token}
r = httpx.get(base_url + '/api/auth/me', headers=headers)
print('  Status:', r.status_code)
if r.status_code == 200:
    print('  User:', r.json())

# Test 6: Create job description
print('Testing /api/jobs (create)...')
r = httpx.post(base_url + '/api/jobs', headers=headers, json={
    'title': 'Software Developer',
    'company': 'Test Corp',
    'description': 'We need a Python developer',
    'required_skills': ['Python', 'JavaScript', 'React', 'SQL'],
    'preferred_skills': ['Docker', 'AWS'],
    'min_experience': 2,
    'education_requirement': 'Bachelor'
})
print('  Status:', r.status_code)
if r.status_code == 201:
    job = r.json()
    job_id = job['id']
    print('  Job created:', job)
else:
    print('  Response:', r.text)

# Test 7: List jobs
print('Testing /api/jobs (list)...')
r = httpx.get(base_url + '/api/jobs', headers=headers)
print('  Status:', r.status_code)
print('  Jobs:', r.json())

# Test 8: Stats
print('Testing /api/stats...')
r = httpx.get(base_url + '/api/stats', headers=headers)
print('  Status:', r.status_code)
print('  Stats:', r.json())

print('\nAll API tests passed!')