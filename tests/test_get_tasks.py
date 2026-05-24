import os
import sys
import json
import unittest
from unittest.mock import MagicMock

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'lambda'))

# Mock boto3 before importing the handler
mock_boto3 = MagicMock()
mock_dynamodb = MagicMock()
mock_table = MagicMock()

mock_boto3.resource.return_value = mock_dynamodb
mock_dynamodb.Table.return_value = mock_table

sys.modules['boto3'] = mock_boto3

import get_tasks

class TestGetTasks(unittest.TestCase):
    def setUp(self):
        mock_table.reset_mock()
        mock_table.scan.side_effect = None
        # Mock database items
        self.mock_items = [
            {
                'taskId': '1',
                'title': 'Buy Milk',
                'description': 'Go to grocery store',
                'status': 'Pending',
                'priority': 'Low',
                'createdAt': '2026-05-24T10:00:00Z'
            },
            {
                'taskId': '2',
                'title': 'Finish Homework',
                'description': 'Math assignment',
                'status': 'Pending',
                'priority': 'High',
                'createdAt': '2026-05-24T11:00:00Z'
            },
            {
                'taskId': '3',
                'title': 'Read Book',
                'description': 'Read Sci-Fi novel',
                'status': 'Completed',
                'priority': 'Medium',
                'createdAt': '2026-05-24T09:00:00Z'
            }
        ]
        mock_table.scan.return_value = {'Items': self.mock_items}

    def test_get_all_tasks_sorted(self):
        event = {}
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertTrue(body['success'])
        self.assertEqual(len(body['data']), 3)
        
        # Verify default sorting by createdAt descending (2, then 1, then 3)
        self.assertEqual(body['data'][0]['taskId'], '2')
        self.assertEqual(body['data'][1]['taskId'], '1')
        self.assertEqual(body['data'][2]['taskId'], '3')

    def test_filter_by_status(self):
        event = {
            'queryStringParameters': {'status': 'Completed'}
        }
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertEqual(len(body['data']), 1)
        self.assertEqual(body['data'][0]['taskId'], '3')

    def test_filter_by_priority(self):
        event = {
            'queryStringParameters': {'priority': 'High'}
        }
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertEqual(len(body['data']), 1)
        self.assertEqual(body['data'][0]['taskId'], '2')

    def test_search_tasks_in_title(self):
        event = {
            'queryStringParameters': {'search': 'milk'}
        }
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertEqual(len(body['data']), 1)
        self.assertEqual(body['data'][0]['title'], 'Buy Milk')

    def test_search_tasks_in_description(self):
        event = {
            'queryStringParameters': {'search': 'assignment'}
        }
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertEqual(len(body['data']), 1)
        self.assertEqual(body['data'][0]['title'], 'Finish Homework')

    def test_search_multiple_fields_case_insensitive(self):
        event = {
            'queryStringParameters': {'search': 'read'}
        }
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertEqual(len(body['data']), 1)
        self.assertEqual(body['data'][0]['taskId'], '3')

    def test_get_tasks_db_error(self):
        mock_table.scan.side_effect = Exception("Scan error")
        event = {}
        response = get_tasks.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 500)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Internal Server Error")

if __name__ == '__main__':
    unittest.main()
