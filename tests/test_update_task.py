import os
import sys
import json
import unittest
from unittest.mock import MagicMock

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'lambda'))

# Define exceptions mock class
class ConditionalCheckFailedException(Exception):
    pass

class MockExceptions:
    ConditionalCheckFailedException = ConditionalCheckFailedException

# Mock boto3 before importing the handler
mock_boto3 = MagicMock()
mock_dynamodb = MagicMock()
mock_table = MagicMock()

mock_dynamodb.meta.client.exceptions = MockExceptions()
mock_boto3.resource.return_value = mock_dynamodb
mock_dynamodb.Table.return_value = mock_table

sys.modules['boto3'] = mock_boto3

import update_task

class TestUpdateTask(unittest.TestCase):
    def setUp(self):
        mock_table.reset_mock()
        mock_table.update_item.return_value = {
            'Attributes': {
                'taskId': '123-abc',
                'title': 'Updated Title',
                'status': 'Completed',
                'priority': 'High'
            }
        }
        mock_table.update_item.side_effect = None

    def test_update_task_success(self):
        event = {
            'pathParameters': {'id': '123-abc'},
            'body': json.dumps({
                'title': 'Updated Title',
                'status': 'Completed',
                'priority': 'High'
            })
        }
        
        response = update_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertTrue(body['success'])
        self.assertEqual(body['data']['title'], 'Updated Title')
        self.assertEqual(body['data']['status'], 'Completed')
        self.assertEqual(body['data']['priority'], 'High')
        mock_table.update_item.assert_called_once()

    def test_update_task_invalid_status(self):
        event = {
            'pathParameters': {'id': '123-abc'},
            'body': json.dumps({
                'status': 'InvalidStatusVal'
            })
        }
        
        response = update_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertIn("Invalid status", body['message'])
        mock_table.update_item.assert_not_called()

    def test_update_task_invalid_priority(self):
        event = {
            'pathParameters': {'id': '123-abc'},
            'body': json.dumps({
                'priority': 'Urgent'
            })
        }
        
        response = update_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertIn("Invalid priority", body['message'])
        mock_table.update_item.assert_not_called()

    def test_update_task_empty_title(self):
        event = {
            'pathParameters': {'id': '123-abc'},
            'body': json.dumps({
                'title': '   '
            })
        }
        
        response = update_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertIn("title' cannot be empty", body['message'])
        mock_table.update_item.assert_not_called()

    def test_update_task_not_found(self):
        # Simulate DynamoDB ConditionalCheckFailedException (task doesn't exist)
        mock_table.update_item.side_effect = ConditionalCheckFailedException("Conditional check failed")
        
        event = {
            'pathParameters': {'id': 'missing-id'},
            'body': json.dumps({
                'title': 'Renamed Task'
            })
        }
        
        response = update_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 404)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Task not found")

    def test_update_task_missing_id_parameter(self):
        event = {
            'pathParameters': {},
            'body': json.dumps({'title': 'New Title'})
        }
        
        response = update_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Task ID is required")
        mock_table.update_item.assert_not_called()

if __name__ == '__main__':
    unittest.main()
