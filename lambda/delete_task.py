import os
import boto3
from utils import build_response

dynamodb = boto3.resource('dynamodb')
TABLE_NAME = os.environ.get('TABLE_NAME', 'Tasks')
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    try:
        # Extract taskId from path parameters
        path_params = event.get('pathParameters') or {}
        task_id = path_params.get('id')
        
        if not task_id:
            return build_response(400, False, "Task ID is required")
            
        # Delete item from DynamoDB
        # Using ConditionExpression to ensure the task exists before deleting
        try:
            table.delete_item(
                Key={'taskId': task_id},
                ConditionExpression="attribute_exists(taskId)"
            )
            return build_response(200, True, "Task deleted successfully")
            
        except dynamodb.meta.client.exceptions.ConditionalCheckFailedException:
            return build_response(404, False, "Task not found")
            
    except Exception as e:
        print(f"Error deleting task: {e}")
        return build_response(500, False, "Internal Server Error")
