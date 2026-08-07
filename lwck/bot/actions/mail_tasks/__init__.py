from lwck.bot.actions.mail_tasks.base import MailTask
from lwck.bot.actions.mail_tasks.mail_event_gift import MailEventGiftTask

MAIL_TASKS: list[MailTask] = [
    MailEventGiftTask(),
]
