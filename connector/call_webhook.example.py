#!/usr/bin/env python3
"""Call an Orca Bot webhook with a pre-authorized action code.

Usage: call_webhook.example.py <action> [task_id]

Before use, replace HOOK_ID below with the first segment of your own
webhook URL. Never put the secret second segment in this file. The secret
lives in Muse secure storage (custom.orca-webhook) and this helper only
handles a surrogate that Muse swaps in for approved requests.
"""
import json
import sys
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HOOK_ID = "<HOOK_ID>"
ALLOWED_ACTIONS = {"status_check", "list_windows", "calculator_test"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def main() -> int:
    if HOOK_ID == "<HOOK_ID>":
        print(json.dumps({"error": "replace HOOK_ID with your webhook identifier first"}))
        return 2
    if len(sys.argv) < 2 or sys.argv[1] not in ALLOWED_ACTIONS:
        print(json.dumps({"error": "action must be one of " + ", ".join(sorted(ALLOWED_ACTIONS))}))
        return 2
    action = sys.argv[1]
    task_id = sys.argv[2] if len(sys.argv) > 2 else "muse-" + uuid.uuid4().hex[:12]
    url = "https://hooks.orca.dev/hooks/" + HOOK_ID
    body = json.dumps({"task_id": task_id, "action": action}).encode()
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "User-Agent": "Muse-Orca-Webhook/1.0"},
    )
    add_surrogate_to_request(request, "custom.orca-webhook",
                             allowed_hosts=["hooks.orca.dev"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=15) as response:
            payload = read_json_response(response)
            print(json.dumps({"task_id": task_id, "action": action,
                              "http_status": response.status, "response": payload}))
            return 0
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        print(json.dumps({"task_id": task_id, "action": action,
                          "http_status": exc.code, "error_body": detail}))
        return 1
    except Exception as exc:
        print(json.dumps({"task_id": task_id, "action": action,
                          "error": type(exc).__name__ + ": " + str(exc)[:300]}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
