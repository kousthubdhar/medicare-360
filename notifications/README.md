# notifications/

Reserved for **Phase 4**: the background worker (Redis queue) that sends in-app, email, SMS,
WhatsApp and push reminders, retries failures and writes `notification_logs`.
The `notifications` and `notification_logs` tables already exist (Phase 1 migration).
