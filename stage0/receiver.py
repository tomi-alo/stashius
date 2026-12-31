"""Stage 0 throwaway: an AWS Lambda function that logs what Instagram sends."""
import base64
import hashlib
import hmac
import os

# Meta's docs don't say which of the two signs Instagram messages, so try both.
SECRET_NAMES = ("APP_SECRET", "INSTAGRAM_APP_SECRET")


def handler(event, context):
    if event["requestContext"]["http"]["method"] == "GET":
        return check_address(event.get("queryStringParameters") or {})
    return receive_message(event)


def check_address(query):
    word = os.environ.get("VERIFY_TOKEN")
    word_matches = bool(word) and query.get("hub.verify_token") == word
    if query.get("hub.mode") != "subscribe" or not word_matches:
        print("address check refused")
        return {"statusCode": 403}
    return {"statusCode": 200, "body": query.get("hub.challenge", "")}


def receive_message(event):
    body = event.get("body") or ""
    # The signature covers the exact bytes Meta sent, so don't parse them first.
    raw = base64.b64decode(body) if event.get("isBase64Encoded") else body.encode()

    matched = matching_secret(raw, event.get("headers", {}).get("x-hub-signature-256", ""))
    if matched is None:
        # Names only: a mistyped setting would otherwise look like a fake message.
        names = ", ".join(name for name in SECRET_NAMES if os.environ.get(name))
        print("message refused: bad signature, secrets set: " + names)
        return {"statusCode": 403}

    print("matched " + matched)
    print(raw.decode())
    return {"statusCode": 200}


def matching_secret(raw, header):
    for name in SECRET_NAMES:
        secret = os.environ.get(name)
        # An empty key would let anyone make a valid signature.
        if not secret:
            continue
        expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
        if hmac.compare_digest(expected.encode(), header.encode()):
            return name
    return None
