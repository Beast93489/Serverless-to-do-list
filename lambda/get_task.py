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
            
        # Fetch item from DynamoDB
        response = table.get_item(Key={'taskId': task_id})
        task_item = response.get('Item')
        
        if not task_item:
            return build_response(404, False, "Task not found")
            
        return build_response(200, True, "Task retrieved successfully", task_item)
        
    except Exception as e:
        print(f"Error retrieving task: {e}")
        return build_response(500, False, "Internal Server Error")
