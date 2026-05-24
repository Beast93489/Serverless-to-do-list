# Architecture Overview

This document explains the serverless architecture used in the **Serverless To-Do List API** project. This is especially useful for understanding the flow of data for a viva or technical presentation.

## High-Level Architecture Diagram

```mermaid
graph LR
    Client([Client App / Postman]) -->|HTTP JSON Request| APIGateway[Amazon API Gateway]
    APIGateway -->|Triggers| Lambda[AWS Lambda Functions]
    Lambda <-->|Reads/Writes JSON| DynamoDB[(Amazon DynamoDB)]
```

## Components

### 1. Client
The client can be a web browser, a mobile app, or a testing tool like Postman or cURL. It sends HTTP requests (GET, POST, PUT, DELETE) to the API Gateway endpoint.

### 2. Amazon API Gateway
API Gateway acts as the "front door" for the application. It receives the HTTP requests from the client, routes them to the appropriate Lambda function based on the path and method, and then returns the Lambda function's response back to the client. It also handles CORS (Cross-Origin Resource Sharing) so web applications can securely call the API.

### 3. AWS Lambda
Lambda is the serverless compute service where the application's business logic resides. We have separated the logic into five modular functions:
- `create_task`: Parses the incoming JSON, validates the title, generates a UUID, and saves the item.
- `get_tasks`: Scans the DynamoDB table to return a list of all tasks. Supports filtering via query parameters.
- `get_task`: Fetches a single item by its `taskId`.
- `update_task`: Updates specific attributes (title, description, status, priority) of an existing task.
- `delete_task`: Removes a task from the database.

Each Lambda function is written in Python and uses the `boto3` library to interact with AWS services.

### 4. Amazon DynamoDB
DynamoDB is a fully managed NoSQL database service. It is highly scalable and perfect for serverless applications. 
- **Table Name**: `Tasks`
- **Partition Key**: `taskId` (String) - This uniquely identifies each task.
Because it's NoSQL, we don't need a rigid schema, but our application enforces the structure (title, description, status, priority, createdAt, updatedAt) before saving data.

## Request Lifecycle Example (POST /tasks)

1. **Client** sends a `POST` request to `https://<api-id>.execute-api.<region>.amazonaws.com/prod/tasks` with a JSON body: `{"title": "Buy groceries"}`.
2. **API Gateway** receives the request and triggers the `create_task` Lambda function, passing the request details (headers, body, etc.) in an `event` object.
3. The **Lambda Function** extracts the body, validates that `title` is present, generates a unique `taskId` and timestamps, and formats the item.
4. The **Lambda Function** uses `boto3` to call `put_item` on the DynamoDB `Tasks` table.
5. **DynamoDB** saves the record and acknowledges success.
6. The **Lambda Function** constructs a JSON response with a `201 Created` status code and returns it to API Gateway.
7. **API Gateway** formats the final HTTP response and sends it back to the **Client**.

---

## Offline Development Architecture

To support local testing and offline debugging without AWS costs or deployment times, the project includes:

- **Local Mock Server (`local_server.py`)**: Uses Python's standard `http.server` to host the exact Lambda handlers and serve the static files from the `public/` directory.
- **Boto3 Resource Mocking**: Intercepts `boto3.resource('dynamodb')` imports and replaces the table actions with custom mock methods.
- **File Persistence**: Simulates database operations by storing, retrieving, and updating items in a local JSON database file (`local_tasks_db.json`).
- **Conditional Integrity**: Mimics DynamoDB's `ConditionExpression="attribute_exists(taskId)"` by raising a custom simulated `ConditionalCheckFailedException` when updating or deleting non-existent tasks, allowing developers to test HTTP error handlers (like 404 responses) locally.
