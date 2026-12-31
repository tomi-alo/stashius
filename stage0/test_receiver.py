import base64
import contextlib
import hashlib
import hmac
import io
import os
import unittest
from unittest import mock

import receiver

ENV = {
    "VERIFY_TOKEN": "my-word",
    "APP_SECRET": "meta-secret",
    "INSTAGRAM_APP_SECRET": "instagram-secret",
}
MESSAGE = '{"text": "hello"}'


def address_check(word):
    return {
        "requestContext": {"http": {"method": "GET"}},
        "queryStringParameters": {
            "hub.mode": "subscribe",
            "hub.verify_token": word,
            "hub.challenge": "12345",
        },
    }


def delivery(body, secret, signed_body=None):
    signed = (signed_body or body).encode()
    signature = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    return {
        "requestContext": {"http": {"method": "POST"}},
        "headers": {"x-hub-signature-256": "sha256=" + signature},
        "body": body,
        "isBase64Encoded": False,
    }


def call(event, **env):
    log = io.StringIO()
    with mock.patch.dict(os.environ, {**ENV, **env}), contextlib.redirect_stdout(log):
        response = receiver.handler(event, None)
    return response, log.getvalue()


class ReceiverTest(unittest.TestCase):
    def test_right_word_sends_the_number_back(self):
        response, _ = call(address_check("my-word"))
        self.assertEqual(response, {"statusCode": 200, "body": "12345"})

    def test_wrong_word_is_refused(self):
        response, _ = call(address_check("guess"))
        self.assertEqual(response["statusCode"], 403)
        self.assertNotIn("12345", response.get("body", ""))

    def test_real_signature_is_logged_and_says_which_secret(self):
        for name in ("APP_SECRET", "INSTAGRAM_APP_SECRET"):
            with self.subTest(name):
                response, log = call(delivery(MESSAGE, ENV[name]))
                self.assertEqual(response["statusCode"], 200)
                self.assertIn(MESSAGE, log)
                self.assertIn("matched " + name, log)
                self.assertNotIn(ENV[name], log)

    def test_one_changed_character_is_refused_and_not_logged(self):
        changed = MESSAGE.replace("hello", "hellp")
        response, log = call(delivery(changed, ENV["APP_SECRET"], signed_body=MESSAGE))
        self.assertEqual(response["statusCode"], 403)
        self.assertNotIn("hellp", log)

    def test_blank_secret_cannot_be_used_to_sign(self):
        response, _ = call(delivery(MESSAGE, ""), INSTAGRAM_APP_SECRET="")
        self.assertEqual(response["statusCode"], 403)

    def test_missing_signature_is_refused(self):
        event = delivery(MESSAGE, ENV["APP_SECRET"])
        event["headers"] = {}
        response, _ = call(event)
        self.assertEqual(response["statusCode"], 403)

    def test_base64_body_is_decoded_before_checking(self):
        event = delivery(MESSAGE, ENV["APP_SECRET"])
        event["body"] = base64.b64encode(MESSAGE.encode()).decode()
        event["isBase64Encoded"] = True
        response, log = call(event)
        self.assertEqual(response["statusCode"], 200)
        self.assertIn(MESSAGE, log)

    def test_refusal_log_names_the_secrets_that_are_set(self):
        _, log = call(delivery(MESSAGE, "wrong"), INSTAGRAM_APP_SECRET="")
        self.assertIn("secrets set: APP_SECRET\n", log)
        self.assertNotIn(ENV["APP_SECRET"], log)

    def test_blank_verify_token_refuses_the_address_check(self):
        response, _ = call(address_check(""), VERIFY_TOKEN="")
        self.assertEqual(response["statusCode"], 403)


if __name__ == "__main__":
    unittest.main()
