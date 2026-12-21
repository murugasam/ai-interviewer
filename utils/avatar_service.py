from typing import Dict

import requests


# Beyond Presence room/agent integration helper. The fixed public API base
# address is used by this module; the API key is supplied by the caller.
def create_avatar_session(
    api_key: str,
    system_prompt: str,
    agent_id: str | None = None,
    avatar_id: str | None = None,
) -> Dict:
    base_url = "https://api.bey.chat"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        if not agent_id:
            if not avatar_id:
                raise RuntimeError(
                    "BEYOND_PRESENCE_AGENT_ID or BEYOND_PRESENCE_AVATAR_ID is required "
                    "for the current Beyond Presence API."
                )
            create_response = requests.post(
                f"{base_url}/v3/agents",
                headers=headers,
                json={
                    "name": "AI Interview Coach",
                    "system_prompt": system_prompt,
                    "conversation_flow": None,
                    "greeting": "Hello. Let’s begin the interview.",
                    "avatar_id": avatar_id,
                    "avatar_background_url": None,
                    "language": "en",
                    "knowledge_ids": [],
                    "active": True,
                    "max_session_length_minutes": 30,
                },
                timeout=30,
            )
            if create_response.status_code >= 400:
                raise RuntimeError(
                    "Beyond Presence agent creation failed "
                    f"({create_response.status_code}): "
                    f"{create_response.text[:500]}"
                )
            agent = create_response.json()
            agent_id = agent.get("id")
            if not agent_id:
                raise RuntimeError(
                    "Beyond Presence created the agent but did not return an agent ID."
                )

        room_response = requests.post(
            f"{base_url}/v3/livekit-rooms",
            headers=headers,
            params={"agent_id": agent_id},
            timeout=30,
        )
        if room_response.status_code >= 400:
            raise RuntimeError(
                "Beyond Presence room creation failed "
                f"({room_response.status_code}): "
                f"{room_response.text[:500]}"
            )
        room = room_response.json()
        room["agent_id"] = agent_id
        return room
    except requests.RequestException as exc:
        raise RuntimeError(f"Could not reach Beyond Presence: {exc}") from exc
