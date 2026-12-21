import base64
from email.message import EmailMessage
from typing import Any

import httpx
import keyring

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode

KEYCHAIN_SERVICE = "ai.epino.desktop"


def _get_secret(key: str) -> str | None:
    try:
        return keyring.get_password(KEYCHAIN_SERVICE, key)
    except Exception:
        return None


def store_keychain_credential(key: str, value: str) -> None:
    keyring.set_password(KEYCHAIN_SERVICE, key, value)


def delete_keychain_credential(key: str) -> None:
    try:
        keyring.delete_password(KEYCHAIN_SERVICE, key)
    except keyring.errors.PasswordDeleteError:
        return


async def prepare_communication_draft(
    platform: str, recipient: str, subject: str, instruction: str
) -> dict[str, Any]:
    """Drafts a message using UNICON 2.0 and pauses at Step 6 Approval Gate before sending."""
    from app.ai_engine.agent import approval_gate
    from app.database.sqlite import db
    from app.model_manager.adapter import model_manager

    task = db.create_task(
        user_request=f"Draft {platform} message to {recipient}",
        description=f"Prepare {platform} draft for Approval Gate",
        status="Running",
        tools_used=[f"{platform}_draft"],
    )
    body = await model_manager.generate(
        f"Draft a clear, concise {platform} message for recipient '{recipient}' "
        f"with subject '{subject}' based on: {instruction}"
    )

    async def _execute_send(payload: dict[str, Any]) -> dict[str, Any]:
        return await send_approved_message(
            platform=payload["platform"],
            recipient=payload["recipient"],
            subject=payload.get("subject", subject),
            body=payload["body"],
        )

    token = approval_gate.register(
        task_id=task["id"],
        action_type="send",
        tool_name=f"{platform}_send",
        target=recipient,
        platform_or_scope=platform,
        payload={
            "platform": platform,
            "recipient": recipient,
            "subject": subject,
            "body": body,
        },
        executor=_execute_send,
    )
    db.update_task(task["id"], status="AwaitingApproval")
    return {
        "task_id": task["id"],
        "approval_required": {
            "approval_token": token,
            "task_id": task["id"],
            "action_type": "send",
            "tool_name": f"{platform}_send",
            "target": recipient,
            "platform_or_scope": platform,
            "draft_title": f"{platform.upper()} Draft ({subject})",
            "draft_body": body,
            "editable": True,
        },
    }


def list_account_statuses() -> list[dict[str, Any]]:
    return [
        {
            "platform": "whatsapp",
            "label": "WhatsApp Business Cloud API",
            "connected": bool(_get_secret("whatsapp_access_token") and _get_secret("whatsapp_phone_number_id")),
            "account_hint": None,
            "notes": "Official Meta Business Cloud API only (approved templates & business account required).",
        },
        {
            "platform": "telegram",
            "label": "Telegram Bot API",
            "connected": bool(_get_secret("telegram_bot_token")),
            "account_hint": None,
            "notes": "Bot-based sending and reading in authorized chats.",
        },
        {
            "platform": "gmail",
            "label": "Gmail API (OAuth)",
            "connected": bool(_get_secret("gmail_oauth_token")),
            "account_hint": None,
            "notes": "OAuth read, summarize, draft, and send after Approval Gate.",
        },
        {
            "platform": "outlook",
            "label": "Microsoft Graph API (Outlook)",
            "connected": bool(_get_secret("ms_graph_oauth_token")),
            "account_hint": None,
            "notes": "OAuth read, summarize, draft, and send after Approval Gate.",
        },
    ]


async def send_approved_message(
    platform: str, recipient: str, subject: str, body: str
) -> dict[str, Any]:
    """Executes an explicitly user-approved send via official platform APIs."""
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            if platform == "whatsapp":
                token = _get_secret("whatsapp_access_token")
                phone_id = _get_secret("whatsapp_phone_number_id")
                if not token or not phone_id:
                    raise _missing_cred_error("WhatsApp Business Cloud API")
                resp = await client.post(
                    f"https://graph.facebook.com/v21.0/{phone_id}/messages",
                    headers={"Authorization": f"Bearer {token}"},
                    json={
                        "messaging_product": "whatsapp",
                        "to": recipient,
                        "type": "text",
                        "text": {"body": body},
                    },
                )
                resp.raise_for_status()
                msg_id = str(resp.json().get("messages", [{}])[0].get("id", "sent"))
                return {"message_id": msg_id, "summary": f"WhatsApp Business message sent ({msg_id})."}

            if platform == "telegram":
                token = _get_secret("telegram_bot_token")
                if not token:
                    raise _missing_cred_error("Telegram Bot API")
                resp = await client.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": recipient, "text": body},
                )
                resp.raise_for_status()
                msg_id = str(resp.json().get("result", {}).get("message_id", "sent"))
                return {"message_id": msg_id, "summary": f"Telegram message sent (id {msg_id})."}

            if platform == "gmail":
                token = _get_secret("gmail_oauth_token")
                if not token:
                    raise _missing_cred_error("Gmail API OAuth")
                mime = EmailMessage()
                mime["To"] = recipient
                mime["Subject"] = subject
                mime.set_content(body)
                raw = base64.urlsafe_b64encode(mime.as_bytes()).decode("ascii")
                resp = await client.post(
                    "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"raw": raw},
                )
                resp.raise_for_status()
                msg_id = str(resp.json().get("id", "sent"))
                return {"message_id": msg_id, "summary": f"Gmail sent (id {msg_id})."}

            if platform == "outlook":
                token = _get_secret("ms_graph_oauth_token")
                if not token:
                    raise _missing_cred_error("Microsoft Graph API OAuth")
                resp = await client.post(
                    "https://graph.microsoft.com/v1.0/me/sendMail",
                    headers={"Authorization": f"Bearer {token}"},
                    json={
                        "message": {
                            "subject": subject,
                            "body": {"contentType": "Text", "content": body},
                            "toRecipients": [{"emailAddress": {"address": recipient}}],
                        }
                    },
                )
                resp.raise_for_status()
                return {"message_id": "accepted", "summary": "Outlook message accepted by Microsoft Graph."}

    except EpinoAppException:
        raise
    except httpx.ConnectError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.NETWORK_UNAVAILABLE,
                user_message="Network unavailable while contacting communication provider.",
                remediation=str(exc),
                retryable=True,
            ),
            status_code=503,
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.COMMUNICATION_API_FAILED,
                user_message=f"{platform} API rejected the request (HTTP {exc.response.status_code}).",
                remediation="Verify OAuth scopes, recipient format, or WhatsApp template approval.",
                retryable=False,
            ),
            status_code=exc.response.status_code,
        ) from exc

    raise EpinoAppException(
        EpinoError(
            code=EpinoErrorCode.COMMUNICATION_API_FAILED,
            user_message=f"Unsupported communication platform '{platform}'.",
            remediation="Supported platforms: whatsapp, telegram, gmail, outlook.",
            retryable=False,
        ),
        status_code=400,
    )


def _missing_cred_error(provider: str) -> EpinoAppException:
    return EpinoAppException(
        EpinoError(
            code=EpinoErrorCode.COMMUNICATION_API_FAILED,
            user_message=f"{provider} credentials are not configured in the OS keychain.",
            remediation="Configure official credentials in Settings / Communication first.",
            retryable=False,
        ),
        status_code=401,
    )


async def check_unread_messages(platform: str, limit: int = 5) -> dict[str, Any]:
    """Fetches recent unread messages from Gmail, Outlook, or Telegram via official APIs."""
    from app.model_manager.adapter import model_manager
    from app.security.prompt_guard import wrap_untrusted_context

    items: list[dict[str, str]] = []
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            if platform == "gmail":
                token = _get_secret("gmail_oauth_token")
                if not token:
                    raise _missing_cred_error("Gmail API OAuth")
                list_resp = await client.get(
                    "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                    headers={"Authorization": f"Bearer {token}"},
                    params={"q": "is:unread", "maxResults": limit},
                )
                list_resp.raise_for_status()
                for msg in list_resp.json().get("messages", [])[:limit]:
                    detail = await client.get(
                        f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{msg['id']}",
                        headers={"Authorization": f"Bearer {token}"},
                        params={"format": "metadata", "metadataHeaders": ["From", "Subject"]},
                    )
                    detail.raise_for_status()
                    payload = detail.json()
                    headers = {
                        h["name"]: h["value"]
                        for h in payload.get("payload", {}).get("headers", [])
                    }
                    items.append(
                        {
                            "sender": headers.get("From", "Unknown"),
                            "subject": headers.get("Subject", "(No subject)"),
                            "snippet": str(payload.get("snippet", "")),
                        }
                    )
            elif platform == "outlook":
                token = _get_secret("ms_graph_oauth_token")
                if not token:
                    raise _missing_cred_error("Microsoft Graph API OAuth")
                resp = await client.get(
                    "https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messages",
                    headers={"Authorization": f"Bearer {token}"},
                    params={
                        "$filter": "isRead eq false",
                        "$top": limit,
                        "$select": "subject,from,bodyPreview",
                    },
                )
                resp.raise_for_status()
                for msg in resp.json().get("value", []):
                    sender = msg.get("from", {}).get("emailAddress", {}).get("address", "Unknown")
                    items.append(
                        {
                            "sender": str(sender),
                            "subject": str(msg.get("subject") or "(No subject)"),
                            "snippet": str(msg.get("bodyPreview") or ""),
                        }
                    )
            elif platform == "telegram":
                token = _get_secret("telegram_bot_token")
                if not token:
                    raise _missing_cred_error("Telegram Bot API")
                resp = await client.post(
                    f"https://api.telegram.org/bot{token}/getUpdates",
                    json={"limit": limit},
                )
                resp.raise_for_status()
                for upd in resp.json().get("result", [])[-limit:]:
                    message = upd.get("message") or upd.get("edited_message") or {}
                    sender = message.get("from", {}).get("username") or str(
                        message.get("chat", {}).get("id", "unknown")
                    )
                    items.append(
                        {
                            "sender": sender,
                            "subject": "Telegram chat message",
                            "snippet": str(message.get("text") or ""),
                        }
                    )
            elif platform == "whatsapp":
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.COMMUNICATION_API_FAILED,
                        user_message="WhatsApp Business Cloud API delivers inbound messages via webhook rather than polling.",
                        remediation="Use WhatsApp Business Cloud API for outbound template/approved-session sends.",
                        retryable=False,
                    ),
                    status_code=400,
                )
            else:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.COMMUNICATION_API_FAILED,
                        user_message=f"Unsupported communication platform '{platform}'.",
                        remediation="Supported platforms: gmail, outlook, telegram, whatsapp.",
                        retryable=False,
                    ),
                    status_code=400,
                )
    except EpinoAppException:
        raise
    except httpx.ConnectError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.NETWORK_UNAVAILABLE,
                user_message="Network unavailable while checking unread messages.",
                remediation=str(exc),
                retryable=True,
            ),
            status_code=503,
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.COMMUNICATION_API_FAILED,
                user_message=f"{platform} API rejected unread check (HTTP {exc.response.status_code}).",
                remediation="Verify OAuth scopes/token validity in OS keychain.",
                retryable=False,
            ),
            status_code=exc.response.status_code,
        ) from exc

    summary = ""
    if items and model_manager.get_status()["loaded"]:
        wrapped = "\n".join(
            wrap_untrusted_context(f"{i['sender']} - {i['subject']}", i["snippet"])
            for i in items
        )
        summary = await model_manager.generate(
            f"Summarize these {platform} unread messages concisely without inventing facts:\n\n{wrapped}"
        )
    elif items:
        summary = "UNICON 2.0 is not loaded; showing fetched unread message headers/snippets."
    else:
        summary = f"No unread messages found on {platform}."

    return {"platform": platform, "count": len(items), "items": items, "summary": summary}
