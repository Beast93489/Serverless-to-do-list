import json
import boto3
import uuid
from datetime import datetime, timezone
import os
from utils import build_response, validate_task_payload

# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb')
# We can set the table name via environment variable, defaulting to 'Tasks'
TABLE_NAME = os.environ.get('TABLE_NAME', 'Tasks')
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    try:
        # Parse incoming JSON body
        body = json.loads(event.get('body', '{}'))
        
        # Validate required fields
        is_valid, error_message = validate_task_payload(body, ['title'])
        if not is_valid:
            return build_response(400, False, error_message)
            
        # Extract data with defaults
        task_id = str(uuid.uuid4())
        title = body.get('title')
        description = body.get('description', '')
        status = body.get('status', 'Pending')
        priority = body.get('priority', 'Medium')
        
        # Validate enums
        if status not in ['Pending', 'Completed']:
            status = 'Pending'
        if priority not in ['Low', 'Medium', 'High']:
            priority = 'Medium'
            
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Construct task item
        task_item = {
            'taskId': task_id,
            'title': title,
            'description': description,
            'status': status,
            'priority': priority,
            'createdAt': timestamp,
            'updatedAt': timestamp
        }
        
        # Save to DynamoDB
        table.put_item(Item=task_item)
        
        return build_response(201, True, "Task created successfully", task_item)
        
    except Exception as e:
        print(f"Error creating task: {e}")
        return build_response(500, False, "Internal Server Error")
