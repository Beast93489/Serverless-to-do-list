import os
import sys
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

# -----------------------------------------------------------------------------
# DynamoDB Mocking & Boto3 Patching
# -----------------------------------------------------------------------------

# Define local JSON database file
DB_FILE = os.path.join(os.path.dirname(__file__), 'local_tasks_db.json')

def load_db():
    if not os.path.exists(DB_FILE):
        return {}
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return {}

def save_db(data):
    try:
        with open(DB_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Failed to write to local database: {e}")

class ConditionalCheckFailedException(Exception):
    pass

class MockMeta:
    def __init__(self):
        class MockClient:
            def __init__(self):
                class MockExceptions:
                    ConditionalCheckFailedException = ConditionalCheckFailedException
                self.exceptions = MockExceptions()
        self.client = MockClient()

class MockTable:
    def __init__(self, name):
        self.name = name

    def put_item(self, Item):
        db = load_db()
        task_id = Item.get('taskId')
        if not task_id:
            raise ValueError("Item must contain taskId")
        db[task_id] = Item
        save_db(db)
        return {'ResponseMetadata': {'HTTPStatusCode': 200}}

    def scan(self):
        db = load_db()
        return {'Items': list(db.values())}

    def get_item(self, Key):
        db = load_db()
        task_id = Key.get('taskId')
        item = db.get(task_id)
        if item:
            return {'Item': item}
        return {}

    def delete_item(self, Key, ConditionExpression=None):
        db = load_db()
        task_id = Key.get('taskId')
        
        if ConditionExpression == "attribute_exists(taskId)":
            if task_id not in db:
                raise ConditionalCheckFailedException("Conditional check failed: Task not found")
        
        if task_id in db:
            del db[task_id]
            save_db(db)
        return {'ResponseMetadata': {'HTTPStatusCode': 200}}

    def update_item(self, Key, UpdateExpression, ExpressionAttributeNames, ExpressionAttributeValues, ConditionExpression=None, ReturnValues=None):
        db = load_db()
        task_id = Key.get('taskId')
        
        if ConditionExpression == "attribute_exists(taskId)":
            if task_id not in db:
                raise ConditionalCheckFailedException("Conditional check failed: Task not found")
                
        item = db.get(task_id)
        if not item:
            # DynamoDB behavior without condition: create a new item (but update_task uses condition so it won't reach here)
            item = {'taskId': task_id}
            
        # Parse expression and update attributes
        # ExpressionAttributeNames: {"#title": "title", ...}
        # ExpressionAttributeValues: {":title": "new title", ...}
        for placeholder, actual_name in ExpressionAttributeNames.items():
            value_placeholder = f":{actual_name}"
            if value_placeholder in ExpressionAttributeValues:
                item[actual_name] = ExpressionAttributeValues[value_placeholder]
                
        db[task_id] = item
        save_db(db)
        return {'Attributes': item}

class MockDynamoDB:
    def __init__(self):
        self.meta = MockMeta()

    def Table(self, name):
        return MockTable(name)

class MockBoto3:
    @staticmethod
    def resource(service_name, **kwargs):
        if service_name == 'dynamodb':
            return MockDynamoDB()
        raise ValueError(f"Mock for service {service_name} not implemented")

# Inject mock boto3 into sys.modules to intercept imports
sys.modules['boto3'] = MockBoto3

# -----------------------------------------------------------------------------
# HTTP Server and Lambda Integration
# -----------------------------------------------------------------------------

# Add lambda directory to path to allow absolute imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'lambda'))

# Import handlers AFTER boto3 has been mocked
import create_task
import get_tasks
import get_task
import update_task
import delete_task

PORT = 5000

class LocalGatewayHandler(BaseHTTPRequestHandler):
    def send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        # API Gateway mock routing
        if path == '/tasks' or path == '/tasks/':
            query_params = urllib.parse.parse_qs(parsed_url.query)
            query_params_flat = {k: v[0] for k, v in query_params.items()} if query_params else None
            
            event = {
                'httpMethod': 'GET',
                'queryStringParameters': query_params_flat,
                'path': '/tasks'
            }
            self.invoke_lambda(get_tasks.lambda_handler, event)
            
        elif path.startswith('/tasks/'):
            task_id = path[len('/tasks/'):].strip('/')
            event = {
                'httpMethod': 'GET',
                'pathParameters': {'id': task_id},
                'path': f'/tasks/{task_id}'
            }
            self.invoke_lambda(get_task.lambda_handler, event)
            
        else:
            self.serve_static(path)

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        if path == '/tasks' or path == '/tasks/':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            event = {
                'httpMethod': 'POST',
                'body': body,
                'path': '/tasks'
            }
            self.invoke_lambda(create_task.lambda_handler, event)
        else:
            self.send_error(404, "Not Found")

    def do_PUT(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        if path.startswith('/tasks/'):
            task_id = path[len('/tasks/'):].strip('/')
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            event = {
                'httpMethod': 'PUT',
                'pathParameters': {'id': task_id},
                'body': body,
                'path': f'/tasks/{task_id}'
            }
            self.invoke_lambda(update_task.lambda_handler, event)
        else:
            self.send_error(404, "Not Found")

    def do_DELETE(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        if path.startswith('/tasks/'):
            task_id = path[len('/tasks/'):].strip('/')
            event = {
                'httpMethod': 'DELETE',
                'pathParameters': {'id': task_id},
                'path': f'/tasks/{task_id}'
            }
            self.invoke_lambda(delete_task.lambda_handler, event)
        else:
            self.send_error(404, "Not Found")

    def invoke_lambda(self, handler, event):
        try:
            response = handler(event, None)
            
            self.send_response(response.get('statusCode', 200))
            
            headers = response.get('headers', {})
            for k, v in headers.items():
                self.send_header(k, v)
                
            if 'Access-Control-Allow-Origin' not in headers:
                self.send_cors_headers()
                
            self.end_headers()
            
            body = response.get('body', '')
            self.wfile.write(body.encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_cors_headers()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            err_resp = json.dumps({"success": False, "message": f"Internal Server Error: {str(e)}"})
            self.wfile.write(err_resp.encode('utf-8'))

    def serve_static(self, path):
        if path == '/' or path == '':
            path = '/index.html'
            
        public_dir = os.path.join(os.path.dirname(__file__), 'public')
        file_path = os.path.join(public_dir, path.lstrip('/'))
        
        resolved_path = os.path.abspath(file_path)
        resolved_public = os.path.abspath(public_dir)
        if not resolved_path.startswith(resolved_public):
            self.send_error(403, "Access Denied")
            return
            
        if os.path.exists(resolved_path) and os.path.isfile(resolved_path):
            self.send_response(200)
            
            # Simple mime-types
            if resolved_path.endswith('.html'):
                self.send_header('Content-Type', 'text/html')
            elif resolved_path.endswith('.css'):
                self.send_header('Content-Type', 'text/css')
            elif resolved_path.endswith('.js'):
                self.send_header('Content-Type', 'application/javascript')
            elif resolved_path.endswith('.svg'):
                self.send_header('Content-Type', 'image/svg+xml')
            elif resolved_path.endswith('.png'):
                self.send_header('Content-Type', 'image/png')
            else:
                self.send_header('Content-Type', 'application/octet-stream')
                
            self.end_headers()
            with open(resolved_path, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, "File Not Found")

def run_server():
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, LocalGatewayHandler)
    print(f"--- Local Server running at http://localhost:{PORT} ---")
    print(f"--- Serving frontend at http://localhost:{PORT}/index.html ---")
    print(f"--- Mock DynamoDB JSON file: {DB_FILE} ---")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Local Server...")
        httpd.server_close()

if __name__ == '__main__':
    run_server()
