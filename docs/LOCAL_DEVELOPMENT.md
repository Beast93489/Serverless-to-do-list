# Local Development & Testing Guide

This project includes a comprehensive offline-first developer workflow, allowing you to run, test, and debug both the API backend and the frontend user interface completely locally—without needing AWS credentials or deploying any resources.

---

## 1. Running the Local Mock Server

We have provided a zero-dependency mock server (`local_server.py`) that uses Python's built-in libraries. It does two things:
1. **Mocks API Gateway and DynamoDB**: It intercepts calls to `boto3` and redirects database CRUD operations to a local file database (`local_tasks_db.json`), persisting data across restarts.
2. **Serves the Frontend**: It hosts the static HTML dashboard on the same port, resolving any CORS issues automatically.

### Start the Server:
Run the following command from the project root:
```bash
python local_server.py
```

### Access the Application:
- Open your browser and navigate to: **`http://localhost:5000`**
- Click **"Test Connection"** to verify that the frontend can successfully communicate with the local API.
- Create, filter, search, edit, and delete tasks to see them persist in `local_tasks_db.json`.

---

## 2. Running the Automated Unit Test Suite

The test suite validates all 5 Lambda handlers (`create_task`, `get_tasks`, `get_task`, `update_task`, `delete_task`), covering success paths, bad inputs, validation errors, and simulated database errors.

Run the tests using Python's standard `unittest` test runner:
```bash
python -m unittest discover -s tests
```

### What is tested:
- **`create_task.py`**: Successful creations, missing field validations, default values for status/priority, and database failures.
- **`get_tasks.py`**: Retriving all tasks, sorting order (newest first), status filtering, priority filtering, and case-insensitive keyword search on both titles and descriptions.
- **`get_task.py`**: Successful lookup by ID, 404 response on non-existent task IDs, and missing parameter validation.
- **`update_task.py`**: Saving updates, validating allowed values for `status` (`Pending`, `Completed`), validating allowed values for `priority` (`Low`, `Medium`, *`High`), and raising 404 when the task does not exist.
- **`delete_task.py`**: Successful deletions, raising 404 on missing tasks, and error handling.

---

## 3. Advantages of the Offline Setup

- **Immediate Feedback Loop**: No waiting for AWS cloud deployments to verify minor adjustments.
- **Zero Cost**: Develop and experiment without generating AWS bills.
- **Robust Mocks**: The mock DynamoDB mimics complex conditional checks, raising matching `ConditionalCheckFailedException` errors.
- **Persistent States**: Inspect or modify the `local_tasks_db.json` file directly to test edge-cases or seed the database.
