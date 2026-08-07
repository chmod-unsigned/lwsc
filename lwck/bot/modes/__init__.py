from lwck.bot.modes.base import BotMode
from lwck.bot.modes.none import NoneMode
from lwck.bot.modes.play import PlayMode
from lwck.bot.modes.schedule_mode import ScheduleMode
from lwck.bot.modes.claim_main_shop import ClaimMainShopMode

AVAILABLE_MODES: list[BotMode] = [
    NoneMode(),
    PlayMode(),
    ScheduleMode(),
    ClaimMainShopMode(),
]
