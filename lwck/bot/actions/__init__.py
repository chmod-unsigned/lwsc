from lwck.bot.actions.base import BotAction
from lwck.bot.actions.help import HelpAction
from lwck.bot.actions.gift import GiftAction
from lwck.bot.actions.mail_notification import MailNotificationAction
from lwck.bot.actions.stamina import StaminaAction
from lwck.bot.actions.morning_routine import MorningRoutineAction
from lwck.bot.actions.main_shop import ClaimMainShopAction
from lwck.bot.actions.search import SearchAction
from lwck.bot.actions.area_center_base import AreaCenterBaseAction

AVAILABLE_ACTIONS: list[BotAction] = [
    HelpAction(),
    GiftAction(),
    MailNotificationAction(),
    StaminaAction(),
    MorningRoutineAction(),
    ClaimMainShopAction(),
    SearchAction(),
    AreaCenterBaseAction(),
]
