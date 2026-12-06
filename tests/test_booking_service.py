import unittest
from unittest.mock import patch

from flask import Flask

from app.services.booking_service import (
    _queue_ticket_email,
    _send_ticket_email_in_background,
)


class TicketEmailQueueTests(unittest.TestCase):
    def test_ticket_email_is_started_in_a_daemon_thread(self):
        app = Flask(__name__)

        with app.app_context(), patch('app.services.booking_service.Thread') as thread:
            _queue_ticket_email(17)

        thread.assert_called_once_with(
            target=_send_ticket_email_in_background,
            args=(app, 17),
            daemon=True,
            name='ticket-email-17',
        )
        thread.return_value.start.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
