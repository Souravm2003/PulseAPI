from django.core.mail import EmailMessage


def send_incident_started_email(incident):
    monitor = incident.monitor

    email = EmailMessage(
        subject=f"Incident started - {monitor.name}",
        body=(
            f"Your monitor '{monitor.name}' is experiencing failures.\n\n"
            f"URL: {monitor.url}\n"
            f"Failure count: {incident.failure_count}\n"
            f"Started at: {incident.started_at}\n"
        ),
        from_email="pulseapi@example.com",
        to=[monitor.user.email],
    )

    email.send()

def send_incident_resolved_email(incident):
    monitor = incident.monitor

    email = EmailMessage(
        subject=f"Incident resolved - {monitor.name}",
        body=(
            f"Your monitor '{monitor.name}' has recovered.\n\n"
            f"URL: {monitor.url}\n"
            f"Resolved at: {incident.resolved_at}\n"
        ),
        from_email="pulseapi@example.com",
        to=[monitor.user.email],
    )

    email.send()