import uuid
from datetime import datetime, timedelta
from googleapiclient.discovery import build
from auth import get_credentials

TIMEZONE = "Asia/Kolkata"


def create_calendar_event(title: str, date_str: str, time_str: str, attendee_email: str) -> dict:
    creds = get_credentials()
    service = build("calendar", "v3", credentials=creds)

    # Combine date + time using datetime.strptime
    start_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    end_dt = start_dt + timedelta(minutes=30)

    event_body = {
        "summary": title,
        "start": {
            "dateTime": start_dt.isoformat(),
            "timeZone": TIMEZONE,
        },
        "end": {
            "dateTime": end_dt.isoformat(),
            "timeZone": TIMEZONE,
        },
        "attendees": [
            {"email": attendee_email}
        ],
        "conferenceData": {
            "createRequest": {
                "requestId": str(uuid.uuid4()),
                "conferenceSolutionKey": {
                    "type": "hangoutsMeet"
                }
            }
        },
    }

    event = service.events().insert(
        calendarId="primary",
        body=event_body,
        conferenceDataVersion=1,
        sendUpdates="all"
    ).execute()

    meet_link = event.get("hangoutLink", "N/A")
    event_link = event.get("htmlLink", "N/A")

    print(f"[Calendar] Event created: {event_link}")
    print(f"[Calendar] Google Meet link: {meet_link}")

    return {
        "event_link": event_link,
        "meet_link": meet_link,
    }
