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

import delete_task

class TestDeleteTask(unittest.TestCase):
    def setUp(self):
        mock_table.reset_mock()
        mock_table.delete_item.return_value = {'ResponseMetadata': {'HTTPStatusCode': 200}}
        mock_table.delete_item.side_effect = None

    def test_delete_task_success(self):
        event = {
            'pathParameters': {'id': '123-abc'}
        }
        
        response = delete_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 200)
        self.assertTrue(body['success'])
        self.assertEqual(body['message'], "Task deleted successfully")
        mock_table.delete_item.assert_called_once_with(
            Key={'taskId': '123-abc'},
            ConditionExpression="attribute_exists(taskId)"
        )

    def test_delete_task_not_found(self):
        # Simulate DynamoDB ConditionalCheckFailedException (task doesn't exist)
        mock_table.delete_item.side_effect = ConditionalCheckFailedException("Conditional check failed")
        
        event = {
            'pathParameters': {'id': 'missing-id'}
        }
        
        response = delete_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 404)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Task not found")

    def test_delete_task_missing_id_parameter(self):
        event = {
            'pathParameters': {}
        }
        
        response = delete_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 400)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Task ID is required")
        mock_table.delete_item.assert_not_called()

    def test_delete_task_db_error(self):
        mock_table.delete_item.side_effect = Exception("DynamoDB connection lost")
        
        event = {
            'pathParameters': {'id': 'some-id'}
        }
        
        response = delete_task.lambda_handler(event, None)
        body = json.loads(response['body'])
        
        self.assertEqual(response['statusCode'], 500)
        self.assertFalse(body['success'])
        self.assertEqual(body['message'], "Internal Server Error")

if __name__ == '__main__':
    unittest.main()
