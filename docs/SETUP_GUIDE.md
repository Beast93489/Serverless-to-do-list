# Setup and Deployment Guide

This guide provides two options to deploy the Serverless To-Do List API to your AWS account.

## Option A: Automated Deployment using AWS SAM (Recommended)

The easiest and most professional way to deploy serverless applications is using Infrastructure as Code (IaC). We have provided an AWS SAM (Serverless Application Model) `template.yaml` file to automate the entire process.

### Prerequisites
1. **AWS CLI** installed and configured with your credentials (`aws configure`).
2. **AWS SAM CLI** installed.

### Deployment Steps
1. Open your terminal and navigate to the project directory: `cd Serverless-to-do-list`
2. Build the serverless application:
   ```bash
   sam build
   ```
3. Deploy the application:
   ```bash
   sam deploy --guided
   ```
4. Follow the prompts (you can use the default options for most, but make sure to answer `y` to "SAM needs to create roles" and "Allow SAM CLI IAM role creation").
5. Once the deployment completes, SAM will output the **ApiUrl** in the terminal. Copy this URL to use with the frontend tester or Postman.

---

## Option B: Manual Deployment via AWS Management Console

If you prefer to understand how the services connect manually, follow these step-by-step instructions.
1. Log in to the AWS Management Console and navigate to **DynamoDB**.
2. Click **Create table**.
3. **Table name**: `Tasks`
4. **Partition key**: `taskId` (String)
5. Leave other settings as default and click **Create table**.

## Step 2: Create IAM Role for Lambda
Lambda needs permission to write logs to CloudWatch and read/write to DynamoDB.
1. Navigate to **IAM** -> **Roles** -> **Create role**.
2. Select **AWS service** and choose **Lambda**. Click Next.
3. Attach the following policies:
   - `AWSLambdaBasicExecutionRole` (for CloudWatch logs)
   - `AmazonDynamoDBFullAccess` (for database access. *Note: In a production environment, you should use a custom policy with least privilege*).
4. Name the role `ToDoListLambdaRole` and click **Create role**.

## Step 3: Create the Lambda Functions
For each of the 5 functions (`create_task`, `get_tasks`, `get_task`, `update_task`, `delete_task`):
1. Navigate to **Lambda** -> **Create function**.
2. Select **Author from scratch**.
3. **Function name**: e.g., `ToDoList-CreateTask`.
4. **Runtime**: Python 3.12 (or latest).
5. **Architecture**: x86_64 or arm64.
6. Under **Change default execution role**, select **Use an existing role** and choose the `ToDoListLambdaRole` created earlier.
7. Click **Create function**.
8. In the Code source editor, create a new file named `utils.py` and paste the contents of `lambda/utils.py`.
9. In `lambda_function.py`, paste the corresponding code (e.g., from `lambda/create_task.py`).
10. Click **Deploy** to save the changes.
*(Repeat this for all 5 functions)*

## Step 4: Set up API Gateway
1. Navigate to **API Gateway** -> **Create API**.
2. Choose **HTTP API** (recommended for lower cost and latency) or **REST API**. We'll use **REST API** for this guide to demonstrate standard REST setups. Click **Build** under REST API.
3. Choose **New API**, Name it `ToDoListAPI`, and click **Create API**.

### Create the /tasks resource
1. Click **Create Resource**.
2. **Resource Name**: `tasks`. Check "Enable API Gateway CORS". Click **Create Resource**.

### Add Methods to /tasks
1. Select the `/tasks` resource.
2. Click **Create Method**.
3. **Method type**: `POST`.
4. **Integration type**: `Lambda function`.
5. Select the region and type the name of your `create_task` function. Click **Create Method**.
6. Repeat the process to create a `GET` method on the `/tasks` resource linked to the `get_tasks` function.

### Create the /tasks/{id} resource
1. Select the `/tasks` resource, click **Create Resource**.
2. **Resource path**: `{id}`. Check "Enable API Gateway CORS". Click **Create Resource**.

### Add Methods to /tasks/{id}
1. Select the `/{id}` resource.
2. Create a `GET` method linked to the `get_task` function.
3. Create a `PUT` method linked to the `update_task` function.
4. Create a `DELETE` method linked to the `delete_task` function.

## Step 5: Deploy the API
1. Click on **Deploy API** from the API Gateway console.
2. **Deployment stage**: `[New Stage]`
3. **Stage name**: `prod`
4. Click **Deploy**.
5. You will be provided an **Invoke URL** (e.g., `https://xyz123.execute-api.us-east-1.amazonaws.com/prod`). 

## Step 6: Test
Copy the Invoke URL. You can now use this URL to interact with your API using Postman, cURL, or the provided static HTML tester.
