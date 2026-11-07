"""Flask CLI commands. Schedule daily with cron, e.g.:  0 18 * * *  cd backend && flask send-daily-reminders"""
import click
from app.models.user import User
from app.services.notification_service import maybe_create_daily_reminder


def register(app):
    @app.cli.command('send-daily-reminders')
    def send_daily_reminders():
        """Create (and email/push) today's reminder for active users who haven't scanned anything today."""
        sent = 0
        for user in User.query.filter_by(is_active=True).all():
            if maybe_create_daily_reminder(user.id):
                sent += 1
        click.echo(f'Daily reminders sent: {sent}')

    @app.cli.command('reset-admin-password')
    @click.argument('email')
    @click.password_option()
    def reset_admin_password(email, password):
        """Set a new password for an administrator account (server access required — there is no public admin reset)."""
        from app import db
        from app.utils.validators import validate_password
        user = User.query.filter_by(email=email.lower(), role='admin').first()
        if not user:
            raise click.ClickException(f'No administrator account {email}')
        ok, msg = validate_password(password)
        if not ok:
            raise click.ClickException(msg)
        user.set_password(password)
        db.session.commit()
        click.echo(f'Password updated for administrator {email}')
