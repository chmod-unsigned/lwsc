from lwck.bot.actions.main_shop.base import MainShopTask
from lwck.bot.actions.main_shop.mall.hot_sale_packs import HotSalePacksTask
from lwck.bot.actions.main_shop.mall.official_event import OfficialEventTask
from lwck.bot.actions.main_shop.mall.weekly_deal import WeeklyDealTask
from lwck.bot.actions.main_shop.mall.super_monthly_pass import SuperMonthlyPassTask
from lwck.bot.actions.main_shop.mall.weekly_pass import WeeklyPassTask
from lwck.bot.actions.main_shop.mall.dawn_fund import DawnFundTask
from lwck.bot.actions.main_shop.mall.diamond import DiamondTask
from lwck.bot.actions.main_shop.mall.gold_brick_mall import GoldBrickMallTask

MALL_TASKS: list[MainShopTask] = [
    HotSalePacksTask(),
    OfficialEventTask(),
    WeeklyDealTask(),
    SuperMonthlyPassTask(),
    WeeklyPassTask(),
    DawnFundTask(),
    DiamondTask(),
    GoldBrickMallTask(),
]

__all__ = [
    "HotSalePacksTask",
    "OfficialEventTask",
    "WeeklyDealTask",
    "SuperMonthlyPassTask",
    "WeeklyPassTask",
    "DawnFundTask",
    "DiamondTask",
    "GoldBrickMallTask",
    "MALL_TASKS",
]
