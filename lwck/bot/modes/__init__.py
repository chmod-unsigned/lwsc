from lwck.bot.modes.base import BotMode
from lwck.bot.modes.none import NoneMode
from lwck.bot.modes.play import PlayMode
from lwck.bot.modes.schedule_mode import ScheduleMode
from lwck.bot.modes.claim_main_shop import ClaimMainShopMode

from lwck.bot.modes.custom import CustomMode

BUILTIN_MODES: list[BotMode] = [
    NoneMode(),
    PlayMode(),
    ScheduleMode(),
    ClaimMainShopMode(),
]

def get_available_modes() -> list[BotMode]:
    """
    Returns built-in modes alongside any user-defined custom modes from modes.yaml / settings.
    """
    from lwck.config.settings import settings, load_custom_modes
    modes = list(BUILTIN_MODES)
    
    custom_data = load_custom_modes() or settings.get_parameter("custom_modes") or []
    if isinstance(custom_data, list):
        for cm in custom_data:
            if isinstance(cm, dict) and "id" in cm and "display_name" in cm and "actions" in cm:
                modes.append(CustomMode(cm["id"], cm["display_name"], cm["actions"]))
                
    return modes

# Legacy compatibility property
class _ModesList(list):
    def __iter__(self):
        return iter(get_available_modes())
        
    def __getitem__(self, item):
        return get_available_modes()[item]
        
    def __len__(self):
        return len(get_available_modes())

AVAILABLE_MODES: list[BotMode] = _ModesList(BUILTIN_MODES)
