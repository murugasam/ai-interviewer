# AI Interview Coach

A Streamlit interview practice app. It collects a candidate's name, target role, and PDF/DOCX resume, then runs a tailored text or video interview and creates a scorecard.

## Run locally

1. Create and activate a Python virtual environment.
2. Install packages with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and add your Groq API key.
4. Start the app with `streamlit run app.py`.

## Free video avatar setup

Beyond Presence currently offers a free plan with 2,500 credits each month, listed as up to 25 conversational-agent minutes, one concurrent session, and stock avatars. The free plan limits each agent session to 3 minutes, so it is suitable for a short demo rather than a full 5–7 question interview. Check the provider's [current pricing](https://www.beyondpresence.ai/pricing) before relying on these limits.

1. Create an account at [Beyond Presence](https://app.bey.chat/) and select its Free plan.
2. In the provider dashboard, create an agent and copy its agent ID and API key. Keep the key private; do not commit `.env`.
3. Set `BEYOND_PRESENCE_API_KEY` and `BEYOND_PRESENCE_AGENT_ID` in `.env`.
4. Set `BEYOND_PRESENCE_EMBED_URL` to `https://bey.chat/YOUR_AGENT_ID` if you want to use the already-created agent as an iframe fallback. The app can also form this URL from the agent ID.
5. Restart Streamlit and select Video Interview. Video mode opens the configured public avatar directly and fills the device viewport. The embed asks the browser for microphone and camera access.

The public iframe uses the agent's instructions saved in Beyond Presence. It does not automatically receive the resume and role collected by this app. Configure and publish an interview agent in Beyond Presence if the public agent should ask the intended questions.

## Microphone troubleshooting

If the avatar does not hear speech while embedded:

- Allow Microphone and Camera for both the Streamlit site and `bey.chat` in the browser's lock/site-control menu.
- Confirm Chrome is using the correct input device in Privacy and security → Site settings → Microphone.
- Use `localhost` or HTTPS. Microphone capture can be unavailable on ordinary non-secure network URLs.
- Use **Open avatar directly** from the video page if browser iframe permission policy blocks the nested call.
- Use **Request microphone access** in the video page to distinguish app-origin permission
  from avatar/STT configuration. `Microphone access OK` confirms the browser can capture
  audio for the Streamlit origin.

The video transcript can be pasted into the transcript box before ending the interview; the scorecard uses it when supplied. Without a transcript, the app evaluates the text fallback conversation. The provider's current free plan is limited to three minutes per conversational-agent session, so consider the text mode for a complete interview.

## Configuration

| Variable | Required | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | Yes | Resume analysis, text interview, and scorecard |
| `BEYOND_PRESENCE_API_KEY` | For API-created avatar session | Provider API authentication |
| `BEYOND_PRESENCE_AGENT_ID` | For API-created session or iframe | Existing provider agent ID |
| `BEYOND_PRESENCE_AVATAR_ID` | Alternative to agent ID for API creation | Stock avatar ID used to create an agent |
| `BEYOND_PRESENCE_EMBED_URL` | Optional | Direct iframe URL, usually `https://bey.chat/<agent-id>` |

Keys can also be configured in Streamlit secrets. Never share keys in chat, screenshots, source files, or version control.
