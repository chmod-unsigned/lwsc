from abc import ABC, abstractmethod
import numpy as np
from lwck.bot.engine import GameEngine
from lwck.cv.detector import TemplateDetector
from lwck.bot.workflow.state import GameState
from lwck.bot.workflow.navigator import Navigator

class WorkflowStep(ABC):
    @abstractmethod
    def run(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector, navigator: Navigator) -> bool:
        pass

class EnsureStateStep(WorkflowStep):
    def __init__(self, target_state: GameState):
        self.target_state = target_state

    def run(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector, navigator: Navigator) -> bool:
        return navigator.navigate_to(self.target_state, engine, screen, coords, detector)

class ClickTemplateStep(WorkflowStep):
    def __init__(self, template_path: str, log_prefix: str = ""):
        self.template_path = template_path
        self.log_prefix = log_prefix

    def run(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector, navigator: Navigator) -> bool:
        return engine.find_and_click(screen, coords, self.template_path, detector, log_prefix=self.log_prefix)

class WorkflowRunner:
    def __init__(self, steps: list[WorkflowStep] = None):
        self.steps = steps or []

    def add_step(self, step: WorkflowStep):
        self.steps.append(step)

    def execute(self, engine: GameEngine, screen: np.ndarray, coords: dict, detector: TemplateDetector, navigator: Navigator) -> bool:
        for i, step in enumerate(self.steps, start=1):
            print(f"[WorkflowRunner] Running step {i}/{len(self.steps)}: {step.__class__.__name__}")
            success = step.run(engine, screen, coords, detector, navigator)
            if not success:
                print(f"[WorkflowRunner] Step {i} failed. Aborting workflow.")
                return False
        return True
