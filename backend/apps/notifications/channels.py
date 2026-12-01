import html
import logging
import re

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils.html import strip_tags

from .models import NotificationSettings

log = logging.getLogger(__name__)


def notify(subject: str, text: str, link_path: str = "/admin/calendar/") -> bool:
    """Отправляет письмо. Текст с простой разметкой: <b>, <i> и переводы строк.
    Пользовательские данные в тексте должны быть уже экранированы.
    Возвращает True, если письмо принято почтовым сервером."""
    cfg = NotificationSettings.get()
    if not (cfg.email_enabled and cfg.email):
        log.warning("Email-уведомления выключены или адрес не указан")
        return False

    url = settings.SITE_URL.rstrip("/") + link_path
    plain = html.unescape(strip_tags(text)) + f"\n\nОткрыть: {url}"
    body = (
        '<div style="font-family:system-ui,Arial,sans-serif;font-size:15px;line-height:1.5">'
        + re.sub(r"\n", "<br>", text)
        + f'<p><a href="{url}" style="background:#2e7d32;color:#fff;padding:10px 16px;'
          'border-radius:6px;text-decoration:none">Открыть календарь</a></p></div>'
    )
    try:
        msg = EmailMultiAlternatives(subject, plain, settings.DEFAULT_FROM_EMAIL, [cfg.email])
        msg.attach_alternative(body, "text/html")
        msg.send()
        return True
    except Exception:
        log.exception("Не удалось отправить письмо")
        return False