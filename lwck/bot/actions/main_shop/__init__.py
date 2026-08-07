from lwck.bot.actions.main_shop.base import MainShopTask
from lwck.bot.actions.main_shop.action import ClaimMainShopAction
from lwck.bot.actions.main_shop.hot_deals import HOT_DEALS_TASKS
from lwck.bot.actions.main_shop.mall import MALL_TASKS

MAIN_SHOP_TASKS: list[MainShopTask] = [
    *HOT_DEALS_TASKS,
    *MALL_TASKS,
]

__all__ = [
    "MainShopTask",
    "ClaimMainShopAction",
    "MAIN_SHOP_TASKS",
    "HOT_DEALS_TASKS",
    "MALL_TASKS",
]
