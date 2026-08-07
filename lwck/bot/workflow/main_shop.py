import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.workflow.base import BaseWorkflow

class MainShopWorkflow(BaseWorkflow):
    ID = "main_shop"
    DISPLAY_NAME = "Main Shop Workflow"

    TAB_HOT_DEALS = "hot_deals"
    TAB_MALL = "mall"
    TABS = [TAB_HOT_DEALS, TAB_MALL]

    HOT_DEALS_TEMPLATE = "assets/lw/en/main_shop/hot_deals/selected.png"
    MALL_TEMPLATE = "assets/lw/en/main_shop/mall/selected.png"
    SHOP_BUTTON_TEMPLATE = "assets/lw/button/main_shop.png"

    # Mall Sub-tabs
    MALL_SUB_HOT_SALE_PACKS = "hot_sale_packs"
    MALL_SUB_OFFICIAL_EVENT = "official_event"
    MALL_SUB_WEEKLY_DEAL = "weekly_deal"
    MALL_SUB_SUPER_MONTHLY_PASS = "super_monthly_pass"
    MALL_SUB_WEEKLY_PASS = "weekly_pass"
    MALL_SUB_DAWN_FUND = "dawn_fund"
    MALL_SUB_DIAMOND = "diamond"
    MALL_SUB_GOLD_BRICK_MALL = "gold_brick_mall"

    MALL_SUB_TAB_TEMPLATES = {
        MALL_SUB_HOT_SALE_PACKS: "assets/lw/en/main_shop/mall/hsp_selected.png",
        MALL_SUB_OFFICIAL_EVENT: "assets/lw/en/main_shop/mall/oe_selected.png",
        MALL_SUB_WEEKLY_DEAL: "assets/lw/en/main_shop/mall/wd_selected.png",
        MALL_SUB_SUPER_MONTHLY_PASS: "assets/lw/en/main_shop/mall/smp_selected.png",
        MALL_SUB_WEEKLY_PASS: "assets/lw/en/main_shop/mall/wp_selected.png",
        MALL_SUB_DAWN_FUND: "assets/lw/en/main_shop/mall/df_selected.png",
        MALL_SUB_DIAMOND: "assets/lw/en/main_shop/mall/d_selected.png",
        MALL_SUB_GOLD_BRICK_MALL: "assets/lw/en/main_shop/mall/gbm_selected.png",
    }

    @property
    def id(self) -> str:
        return self.ID

    @property
    def display_name(self) -> str:
        return self.DISPLAY_NAME

    def get_current_tab_state(self, screen: np.ndarray, detector: TemplateDetector) -> tuple[str, str | None] | None:
        """
        Determines the current main tab and sub-tab in a single pass, ordering candidate matches by confidence score descending.
        Returns (tab_name, sub_tab_name) or None if not open.
        """
        candidates = [
            ((self.TAB_HOT_DEALS, None), self.HOT_DEALS_TEMPLATE),
            ((self.TAB_MALL, self.MALL_SUB_HOT_SALE_PACKS), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_HOT_SALE_PACKS]),
            ((self.TAB_MALL, self.MALL_SUB_OFFICIAL_EVENT), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_OFFICIAL_EVENT]),
            ((self.TAB_MALL, self.MALL_SUB_WEEKLY_DEAL), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_WEEKLY_DEAL]),
            ((self.TAB_MALL, self.MALL_SUB_SUPER_MONTHLY_PASS), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_SUPER_MONTHLY_PASS]),
            ((self.TAB_MALL, self.MALL_SUB_WEEKLY_PASS), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_WEEKLY_PASS]),
            ((self.TAB_MALL, self.MALL_SUB_DAWN_FUND), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_DAWN_FUND]),
            ((self.TAB_MALL, self.MALL_SUB_DIAMOND), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_DIAMOND]),
            ((self.TAB_MALL, self.MALL_SUB_GOLD_BRICK_MALL), self.MALL_SUB_TAB_TEMPLATES[self.MALL_SUB_GOLD_BRICK_MALL]),
            ((self.TAB_MALL, None), self.MALL_TEMPLATE),
        ]
        best = detector.match_best(screen, candidates, threshold=0.8)
        if best:
            return best[0]
        return None

    def get_current_tab(self, screen: np.ndarray, detector: TemplateDetector) -> str | None:
        state = self.get_current_tab_state(screen, detector)
        return state[0] if state else None

    def get_current_sub_tab(self, screen: np.ndarray, detector: TemplateDetector) -> str | None:
        state = self.get_current_tab_state(screen, detector)
        return state[1] if state else None

    def ensure_open(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> tuple[str, str | None] | None:
        """
        Ensures the Main Shop is open. Returns (tab_name, sub_tab_name), or None if failed.
        """
        state = self.get_current_tab_state(screen, detector)
        if state:
            return state

        print(f"[{self.display_name}] Main Shop not open. Attempting to open...")
        if engine.find_and_click(
            screen,
            coords,
            self.SHOP_BUTTON_TEMPLATE,
            detector,
            threshold=0.7,
            log_prefix=self.display_name
        ):
            engine.sleep(0.5)
            new_screen = engine.get_screenshot()
            if new_screen is not None:
                screen = new_screen
            return self.get_current_tab_state(screen, detector)
        return None

    def ensure_tab(self, target_tab: str, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        """
        Ensures the specified tab ('hot_deals' or 'mall') is active.
        """
        if target_tab not in self.TABS:
            print(f"[{self.display_name}] Unknown tab: {target_tab}")
            return False

        state = self.get_current_tab_state(screen, detector)
        if state and state[0] == target_tab:
            engine.active_tab = state[0]
            engine.active_sub_tab = state[1]
            return True

        button_template = getattr(self, f"{target_tab.upper()}_BUTTON_TEMPLATE", None)
        if button_template:
            print(f"[{self.display_name}] Switching tab to '{target_tab}'...")
            clicked = engine.find_and_click(screen, coords, button_template, detector, log_prefix=self.display_name)
            if clicked:
                engine.sleep(0.5)
                new_screen = engine.get_screenshot()
                if new_screen is not None:
                    screen = new_screen
                state = self.get_current_tab_state(screen, detector)

        if state and state[0] == target_tab:
            engine.active_tab = state[0]
            engine.active_sub_tab = state[1]
            print(f"[{self.display_name}] Successfully switched to '{target_tab}' tab.")
            return True

        print(f"[{self.display_name}] Could not confirm switch to tab '{target_tab}'.")
        return False

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector) -> bool:
        state = self.ensure_open(engine, screen, coords, detector)
        if not state:
            print(f"[{self.display_name}] Failed to open Main Shop.")
            engine.current_menu = None
            engine.active_tab = None
            engine.active_sub_tab = None
            return False

        active_tab, active_sub_tab = state
        engine.current_menu = self.ID
        engine.active_tab = active_tab
        engine.active_sub_tab = active_sub_tab
        print(f"[{self.display_name}] Main Shop is open (current_menu='{self.ID}', active_tab='{active_tab}', active_sub_tab='{active_sub_tab}').")
        return True
