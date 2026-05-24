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

import get_task

class TestGetTask(unittest.TestCase):
    def setUp(self):
        mock_table.reset_mock()
        mock_table.get_item.side_effect = None
        mock_table.get_item.return_value = {}

    def test_get_task_success(self):
        task_item = {
            'taskId': '123-abc',
            'title': 'Test Get Task',
            'status': 'Pending'
        }
        mock_table.get_item.return_value = {'Item': task_item}
        
        event = {
            'pathParameters': {'id': '123-abc'}
        }
        
        response = get_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertTrue(body['success'])
        self.assertEqual(body['data']['taskId'], '123-abc')
        self.assertEqual(body['data']['title'], 'Test Get Task')
        mock_table.get_item.assert_called_once_with(Key={'taskId': '123-abc'})

    def test_get_task_not_found(self):
        mock_table.get_item.return_value = {} # returns no item
        
        event = {
            'pathParameters': {'id': 'missing-id'}
        }
        
        response = get_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 404)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Task not found")

    def test_get_task_missing_id_parameter(self):
        event = {
            'pathParameters': {} # Empty or None id
        }
        
        response = get_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Task ID is required")
        mock_table.get_item.assert_not_called()

    def test_get_task_db_error(self):
        mock_table.get_item.side_effect = Exception("Get item DB failure")
        
        event = {
            'pathParameters': {'id': 'some-id'}
        }
        
        response = get_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 500)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Internal Server Error")

if __name__ == '__main__':
    unittest.main()
