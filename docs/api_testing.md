# API Testing Guide

You can test the API using tools like Postman, or `curl` from your terminal. Replace `YOUR_API_URL` with the Invoke URL provided by API Gateway (e.g., `https://xyz123.execute-api.us-east-1.amazonaws.com/prod`).

## 1. Create a Task (POST /tasks)

**cURL command**:
```bash
curl -X POST YOUR_API_URL/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Complete mini project", "description": "Finish the serverless to-do list API", "priority": "High"}'
```

**Expected Response (201 Created)**:
```json
{
  "success": true,
  "message": "Task created successfully",
  "data": {
    "taskId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "title": "Complete mini project",
    "description": "Finish the serverless to-do list API",
    "status": "Pending",
    "priority": "High",
    "createdAt": "2024-10-25T12:00:00.000000+00:00",
    "updatedAt": "2024-10-25T12:00:00.000000+00:00"
  }
}
```

## 2. Get All Tasks (GET /tasks)

**cURL command**:
```bash
curl YOUR_API_URL/tasks
```

**Expected Response (200 OK)**:
```json
{
  "success": true,
  "message": "Tasks retrieved successfully",
  "data": [
    {
      "taskId": "a1b2c3d4-...",
      "title": "Complete mini project",
      "status": "Pending",
      "...": "..."
    }
  ]
}
```

*Optional Filtering*: `GET /tasks?status=Pending`

## 3. Get a Specific Task (GET /tasks/{id})

**cURL command**:
```bash
curl YOUR_API_URL/tasks/a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d
```

**Expected Response (200 OK)**:
```json
{
  "success": true,
  "message": "Task retrieved successfully",
  "data": {
    "taskId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "title": "Complete mini project",
    "status": "Pending"
  }
}
```

## 4. Update a Task (PUT /tasks/{id})

Let's mark it as completed.

**cURL command**:
```bash
curl -X PUT YOUR_API_URL/tasks/a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d \
     -H "Content-Type: application/json" \
     -d '{"status": "Completed"}'
```

**Expected Response (200 OK)**:
```json
{
  "success": true,
  "message": "Task updated successfully",
  "data": {
    "taskId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "status": "Completed",
    "updatedAt": "2024-10-25T13:00:00.000000+00:00"
  }
}
```

## 5. Delete a Task (DELETE /tasks/{id})

**cURL command**:
```bash
curl -X DELETE YOUR_API_URL/tasks/a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d
```

**Expected Response (200 OK)**:
```json
{
  "success": true,
  "message": "Task deleted successfully"
}
```
