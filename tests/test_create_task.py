import os
import sys
import json
import unittest
from unittest.mock import MagicMock, patch

# Configure sys.path so the test runner can find lambda and utils
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'lambda'))

# Mock boto3 before importing the handler
mock_boto3 = MagicMock()
mock_dynamodb = MagicMock()
mock_table = MagicMock()

mock_boto3.resource.return_value = mock_dynamodb
mock_dynamodb.Table.return_value = mock_table

sys.modules['boto3'] = mock_boto3

import create_task

class TestCreateTask(unittest.TestCase):
    def setUp(self):
        # Reset mock behaviors before each test
        mock_table.reset_mock()
        mock_table.put_item.side_effect = None
        mock_table.put_item.return_value = {'ResponseMetadata': {'HTTPStatusCode': 200}}

    def test_create_task_success(self):
        event = {
            'body': json.dumps({
                'title': 'Test Task',
                'description': 'Test Description',
                'priority': 'High'
            })
        }
        
        response = create_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 201)
        self.assertTrue(body['success'])
        self.assertEqual(body['message'], "Task created successfully")
        self.assertEqual(body['data']['title'], 'Test Task')
        self.assertEqual(body['data']['description'], 'Test Description')
        self.assertEqual(body['data']['priority'], 'High')
        self.assertEqual(body['data']['status'], 'Pending')
        
        # Verify DynamoDB put_item was called
        mock_table.put_item.assert_called_once()
        put_args = mock_table.put_item.call_args[1]
        self.assertEqual(put_args['Item']['title'], 'Test Task')
        self.assertEqual(put_args['Item']['priority'], 'High')

    def test_create_task_missing_title(self):
        event = {
            'body': json.dumps({
                'description': 'No title provided'
            })
        }
        
        response = create_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertIn("Field 'title' is required", body['message'])
        mock_table.put_item.assert_not_called()

    def test_create_task_enum_validation_defaults(self):
        # Pass invalid priority and status, checking that they fallback to defaults
        event = {
            'body': json.dumps({
                'title': 'Test Defaults',
                'status': 'Finished', # Invalid (should default to Pending)
                'priority': 'Critical' # Invalid (should default to Medium)
            })
        }
        
        response = create_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 201)
        self.assertEqual(body['data']['status'], 'Pending')
        self.assertEqual(body['data']['priority'], 'Medium')

    def test_create_task_server_error(self):
        # Simulate DynamoDB Exception
        mock_table.put_item.side_effect = Exception("DynamoDB connection failed")
        
        event = {
            'body': json.dumps({'title': 'Test Error'})
        }
        
        response = create_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 500)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Internal Server Error")

if __name__ == '__main__':
    unittest.main()
