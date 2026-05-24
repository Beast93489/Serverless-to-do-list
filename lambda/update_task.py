import json
import os
import boto3
from datetime import datetime, timezone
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
            
        # Parse incoming JSON body
        body = json.loads(event.get('body', '{}'))
        
        if not body:
            return build_response(400, False, "Request body is empty")
            
        # Validate fields if provided in request body
        if 'status' in body and body['status'] not in ['Pending', 'Completed']:
            return build_response(400, False, "Invalid status. Allowed values: 'Pending', 'Completed'")
            
        if 'priority' in body and body['priority'] not in ['Low', 'Medium', 'High']:
            return build_response(400, False, "Invalid priority. Allowed values: 'Low', 'Medium', 'High'")
            
        if 'title' in body and not str(body['title']).strip():
            return build_response(400, False, "Field 'title' cannot be empty.")
            
        # Build update expression
        update_expr_parts = []
        expr_attr_values = {}
        expr_attr_names = {}
        
        # Allowed fields to update
        allowed_fields = ['title', 'description', 'status', 'priority']
        for field in allowed_fields:
            if field in body:
                # Use expression attribute names to avoid reserved keyword conflicts (like 'status')
                expr_attr_names[f'#{field}'] = field
                expr_attr_values[f':{field}'] = body[field]
                update_expr_parts.append(f"#{field} = :{field}")
                
        if not update_expr_parts:
            return build_response(400, False, "No valid fields provided for update")
            
        # Add updatedAt timestamp
        timestamp = datetime.now(timezone.utc).isoformat()
        expr_attr_names['#updatedAt'] = 'updatedAt'
        expr_attr_values[':updatedAt'] = timestamp
        update_expr_parts.append("#updatedAt = :updatedAt")
        
        update_expression = "SET " + ", ".join(update_expr_parts)
        
        # Update item in DynamoDB
        # We use condition expression to ensure the item exists
        try:
            response = table.update_item(
                Key={'taskId': task_id},
                UpdateExpression=update_expression,
                ExpressionAttributeNames=expr_attr_names,
                ExpressionAttributeValues=expr_attr_values,
                ConditionExpression="attribute_exists(taskId)",
                ReturnValues="ALL_NEW"
            )
            updated_task = response.get('Attributes')
            return build_response(200, True, "Task updated successfully", updated_task)
            
        except dynamodb.meta.client.exceptions.ConditionalCheckFailedException:
            return build_response(404, False, "Task not found")
            
    except Exception as e:
        print(f"Error updating task: {e}")
        return build_response(500, False, "Internal Server Error")
