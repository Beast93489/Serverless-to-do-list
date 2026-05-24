import os
import boto3
from utils import build_response

dynamodb = boto3.resource('dynamodb')
TABLE_NAME = os.environ.get('TABLE_NAME', 'Tasks')
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    try:
        # Check for query string parameters (for filtering)
        query_params = event.get('queryStringParameters') or {}
        status_filter = query_params.get('status')
        priority_filter = query_params.get('priority')
        search_query = query_params.get('search')
        
        # Scan the table (for a small/academic project, scan is fine)
        response = table.scan()
        tasks = response.get('Items', [])
        
        # Apply filtering if requested
        if status_filter:
            tasks = [task for task in tasks if task.get('status') == status_filter]
            
        if priority_filter:
            tasks = [task for task in tasks if task.get('priority') == priority_filter]
            
        if search_query:
            search_query_lower = search_query.lower()
            tasks = [
                task for task in tasks 
                if search_query_lower in task.get('title', '').lower() or 
                   search_query_lower in task.get('description', '').lower()
            ]
            
        # Optional: Sort by createdAt descending
        tasks.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
            
        return build_response(200, True, "Tasks retrieved successfully", tasks)
        
    except Exception as e:
        print(f"Error retrieving tasks: {e}")
        return build_response(500, False, "Internal Server Error")
