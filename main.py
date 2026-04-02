from ai_parser import extract_meeting_details
from calendar_service import create_calendar_event
from email_service import send_meeting_email


def main():
    print("=" * 55)
    print("       AI Meeting Scheduler Agent")
    print("=" * 55)

    # STEP 1: Take user input
    user_input = input("\nDescribe the meeting you want to schedule:\n> ").strip()

    if not user_input:
        print("[ERROR] No input provided. Exiting.")
        return

    # STEP 2: Extract meeting details via AI
    print("\n[AI] Extracting meeting details...")
    details = extract_meeting_details(user_input)

    if "error" in details:
        print(f"[ERROR] AI extraction failed: {details['error']}")
        return

    title       = details.get("title", "").strip()
    date_str    = details.get("date", "").strip()
    time_str    = details.get("time", "").strip()
    person_name = details.get("person_name", "").strip()

    if not all([title, date_str, time_str, person_name]):
        print("[ERROR] AI returned incomplete data. Exiting.")
        return

    print(f"\n[AI] Extracted:")
    print(f"     Title  : {title}")
    print(f"     Date   : {date_str}")
    print(f"     Time   : {time_str} IST")
    print(f"     Person : {person_name}")

    # STEP 3: MANDATORY — Ask for email using input()
    print(f"\nEnter email address for {person_name}: ", end="")
    email = input().strip()

    if not email:
        print("[ERROR] Email cannot be empty. Exiting.")
        return

    if "@" not in email or "." not in email.split("@")[-1]:
        print("[ERROR] Invalid email format. Exiting.")
        return

    # STEP 4: Create Google Calendar event with Meet link
    print("\n[Calendar] Creating Google Calendar event...")
    try:
        result = create_calendar_event(title, date_str, time_str, email)
    except Exception as e:
        print(f"[ERROR] Calendar event creation failed: {e}")
        return

    meet_link  = result.get("meet_link", "N/A")
    event_link = result.get("event_link", "N/A")

    # STEP 5: Send confirmation email
    print("\n[Email] Sending confirmation email...")
    success = send_meeting_email(
        to_email=email,
        person_name=person_name,
        title=title,
        date_str=date_str,
        time_str=time_str,
        meet_link=meet_link,
    )

    # FINAL SUMMARY
    print("\n" + "=" * 55)
    print("            MEETING SCHEDULED SUCCESSFULLY")
    print("=" * 55)
    print(f"  Title     : {title}")
    print(f"  Date/Time : {date_str} at {time_str} IST")
    print(f"  Attendee  : {person_name} <{email}>")
    print(f"  Meet Link : {meet_link}")
    print(f"  Calendar  : {event_link}")
    print(f"  Email Sent: {'Yes' if success else 'Failed (check SMTP)'}")
    print("=" * 55)


if __name__ == "__main__":
    main()
