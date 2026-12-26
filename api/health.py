import json
import os


def handler(request):
    """Health check endpoint."""
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps({
            "status": "ok",
            "env_file_found": bool(os.environ.get("DATABASE_URL")),
            "mercadopago_token_set": bool(os.environ.get("MP_ACCESS_TOKEN")),
            "public_base_url_https": True,
        }),
    }