# Serverless To-Do List API

This is a complete, cloud-native serverless mini-project for managing to-do tasks. It is built entirely on AWS using **API Gateway**, **Lambda**, and **DynamoDB**.

This project provides a fully functional REST API capable of CRUD (Create, Read, Update, Delete) operations, demonstrating fundamental cloud computing principles suitable for an academic portfolio or viva presentation.

## Features

- **Serverless Architecture**: No servers to manage, scales automatically.
- **RESTful API endpoints**: Adheres to standard REST principles.
- **DynamoDB integration**: Persistent NoSQL data storage.
- **Data Validation**: Checks for required fields and invalid parameters.
- **CORS Support**: Ready to be consumed by any frontend web application.
- **Filtering**: Filter tasks by status (e.g., `?status=Pending`).

## Project Structure

```text
Serverless-to-do-list/
├── lambda/                 # AWS Lambda function source code (Python)
│   ├── create_task.py      # POST /tasks
│   ├── get_tasks.py        # GET /tasks
│   ├── get_task.py         # GET /tasks/{id}
│   ├── update_task.py      # PUT /tasks/{id}
│   ├── delete_task.py      # DELETE /tasks/{id}
│   └── utils.py            # Shared utility functions
├── docs/                   # Documentation and guides
│   ├── ARCHITECTURE.md     # In-depth architectural explanation
│   ├── SETUP_GUIDE.md      # Instructions on how to deploy to AWS
│   └── api_testing.md      # Sample payloads and curl commands
├── public/                 # Optional Frontend
│   └── index.html          # Simple static HTML tester for the API
├── template.yaml           # AWS SAM (Infrastructure as Code) template
└── README.md               # This file
```

## Getting Started

To understand the architecture, please read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
For instructions on how to set up and deploy this project to your AWS account, see [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md).
To test the API once it is deployed, check out [docs/api_testing.md](docs/api_testing.md).

## Technology Stack

- **Compute**: AWS Lambda (Python 3.x)
- **API Management**: Amazon API Gateway
- **Database**: Amazon DynamoDB
- **Data Format**: JSON
