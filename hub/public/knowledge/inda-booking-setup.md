# Discovery call booking (Microsoft Bookings)

The website button **Book a discovery call** opens a booking calendar on the Contact page. It runs on Microsoft Bookings, which is part of INDA’s Microsoft 365. Meetings get a Teams link automatically and land in Outlook calendars. Until the booking page exists, the button leads to the contact form.

INDA creates the page itself, in INDA’s Microsoft 365, by someone with an INDA account. Nobody outside INDA needs a login.

## 1. Check the licence
Bookings is included in Microsoft 365 Business Standard and Business Premium and most Enterprise plans. Open **outlook.office.com/bookings**. If it does not open, ask the Microsoft 365 administrator to enable Bookings for the account.

## 2. Create the booking page
- Name: **INDA Group – Discovery call**
- Business email: **info@inda-group.com**
- Time zone: **Central European Time (Belgrade)**
- Logo: the INDA logo PNG from the hub (Design system › Logo)
- Language: English

## 3. The meeting type
- Name: **Discovery call**
- Duration: **30 minutes**
- Location: **Microsoft Teams meeting** (switch on “Add online meeting”)
- Buffer after the meeting: 15 minutes
- Minimum notice: 24 hours; booking window: 30 days ahead
- Hours: Monday–Friday, 9:00–17:00 CET
- Staff: Dragana Nerandžić (and one more person as cover, if available). Bookings checks their Outlook calendars so busy times are not offered.

Description shown to visitors:
> A 30-minute call with INDA Group. Tell us about your programme, timeline and the people you need. We will tell you honestly whether and how we can help.

## 4. Questions before booking
Keep them short. Only name and email are required.
1. Company
2. Your role
3. What would you like to discuss? (Core banking · SAP · Project Management as a Service · IT outsourcing · Partnership · Other)
4. Anything we should know before the call? (optional, free text)

## 5. Confirmation and reminder
- Confirmation email: on (Bookings sends the Teams link and calendar invitation).
- Reminder: 24 hours before.
- Confirmation text:
> Thank you for booking a discovery call with INDA Group. The Teams link is in the calendar invitation. If the time no longer works, you can reschedule from the same email.

## 6. Privacy
- In the page settings, add the link to the privacy policy: **https://inda-group.com/privacy/**
- Do not ask for more than the questions above.
- Bookings data stays in INDA’s Microsoft 365, which helps with GDPR and with banks’ supplier checks.

## 7. Publish and send two things to the web team
1. **Publish** the booking page.
2. Copy the **page link** (it looks like `https://outlook.office.com/book/INDAGroupDiscoverycall@inda-group.com/`).
3. Send that link to the web team. It is a public link, it is safe to send by email.

The web team pastes it into the site settings (`booking` in `packages/ui/src/brands.ts`). From then on the Contact page shows the calendar, and every “Book a discovery call” button opens it.

## 8. Test
Book one test call yourself from the website, check that the invitation and Teams link arrive, then cancel it.
