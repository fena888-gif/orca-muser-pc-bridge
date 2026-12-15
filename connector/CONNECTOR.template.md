# Orca Webhook

範本文件。複製到 Muse 的 custom connectors 目錄後，把 `<HOOK_ID>` 換成你自己的 webhook 第一段識別碼。密鑰永遠不要寫進這份文件。

- `custom.orca-webhook` lets Muse trigger the user's Orca Bot automation on their Windows PC through Orca Cloud.
- It authenticates with the registered `api_key` credential and calls only `hooks.orca.dev`.
- The helper posts one pre-authorized action code and refuses any other action.

## Connect

Register the connection with these details:

```json
{
  "provider": "orca-webhook",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["hooks.orca.dev"]
}
```

- The webhook URL shape is `https://hooks.orca.dev/hooks/<HOOK_ID>/<SECRET>`.
- `<HOOK_ID>` goes in the path. `<SECRET>` is entered only on the secure page and sent as `Authorization: Bearer`.
- Do not put both segments into a single path parameter. The slash can be encoded during substitution and the call returns 401.
- Prove access with the harmless `status_check` action through the helper.

## Credentials

- The registered connection holds the credential. Helpers use the dynamic credentials surrogate, and Muse swaps in the real credential only on an approved request to a registered host.
- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log.
- Never ask the user to paste a secret in chat.
- Keep redirects disabled on authenticated requests.
- On a 401 or 403, check the request first. Confirm the host, the path identifier, the Bearer placement and that only the second segment was entered on the secure page.
- Reconnect only when a request that carried the credential is still rejected.

## Trigger a pre-authorized action

- The webhook body carries only `task_id` and `action`, because Orca hands webhook content to the Bot as information rather than instructions.
- Allowed actions are `status_check`, `list_windows` and `calculator_test`. The helper rejects anything else before sending.
- The Bot reports the result in its own Orca chat. Muse cannot read that report, so ask the user what the Bot showed, quoting the `task_id`.
- A timeout does not prove the call failed. Check the Bot chat or automation run history for the `task_id` before sending again.

## Limits

- This connector cannot send arbitrary task text or commands. New actions must first be written into the Bot automation rules by the user.
- Result reporting back to Muse is not wired up by the webhook itself.
