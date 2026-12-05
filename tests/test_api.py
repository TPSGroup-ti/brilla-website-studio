import unittest
from fastapi.testclient import TestClient
from app.main import app

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_endpoint_reports_service(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['service'], 'brilla-website-studio')

    def test_project_creation_returns_draft(self):
        response = self.client.post('/api/projects', json={'name': 'Studio API Test', 'framework': 'nextjs', 'target': 'vercel'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['status'], 'draft')

    def test_unknown_target_is_rejected(self):
        response = self.client.post('/api/projects', json={'name': 'Bad Target', 'target': 'nowhere'})
        self.assertEqual(response.status_code, 422)

    def test_dashboard_is_served(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Brilla Website Studio', response.text)

if __name__ == '__main__':
    unittest.main()
