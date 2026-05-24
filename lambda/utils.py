import json
import decimal

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def build_response(status_code, success, message, data=None):
    body = {
        "success": success,
        "message": message
    }
    if data is not None:
        body["data"] = data
        
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "OPTIONS,POST,GET,PUT,DELETE"
        },
        "body": json.dumps(body, cls=DecimalEncoder)
    }

def validate_task_payload(payload, required_fields):
    for field in required_fields:
        if field not in payload or not str(payload[field]).strip():
            return False, f"Field '{field}' is required and cannot be empty."
    return True, ""
