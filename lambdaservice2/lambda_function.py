
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    logger.info("Service2 Lambda function started")
    logger.info("Request ID: %s", context.aws_request_id)

    try:
        logger.info("Processing Service2 request")

        # Business logic
        message = "Lambda Service2 executed successfully"

        logger.info("Service2 execution completed successfully")

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": message
            })
        }

    except Exception:
        logger.exception("Error occurred in Service2")

        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": "Internal server error"
            })
        }
