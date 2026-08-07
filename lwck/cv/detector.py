import cv2
import numpy as np
import logging

# Setup a dedicated logger for warnings
logger = logging.getLogger("cv_detector")
logger.setLevel(logging.WARNING)
if not logger.handlers:
    fh = logging.FileHandler("warnings.log")
    fh.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(fh)

class TemplateDetector:

    def __init__(self):
        self._cached_templates = {}

    def _get_template(self, template_path: str) -> np.ndarray | None:
        if template_path not in self._cached_templates:
            template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
            if template is None:
                logger.warning(f"Could not load template asset at: {template_path}")
                return None
            self._cached_templates[template_path] = template
        return self._cached_templates[template_path]

    def _save_failed_match(self, scene_bgr: np.ndarray, template_path: str, max_loc: tuple[int, int], template_shape: tuple[int, ...], max_val: float):
        import os
        import time
        try:
            os.makedirs("screenshots", exist_ok=True)
            h, w = template_shape[:2]
            x, y = max_loc
            crop = scene_bgr[y:y+h, x:x+w]
            if crop.size > 0:
                template_name = os.path.splitext(os.path.basename(template_path))[0]
                timestamp = int(time.time() * 1000)
                filename = f"screenshots/fail_{template_name}_{max_val:.2f}_{timestamp}.png"
                cv2.imwrite(filename, crop)
                print(f"[CV] Saved failed match crop score={max_val:.4f} to {filename}")
        except Exception as e:
            print(f"[CV] Failed to save crop: {e}")

    def match(self, scene_bgr: np.ndarray, template_path: str, threshold: float = 0.8) -> bool:
        if scene_bgr is None:
            print("[KO] Input scene matrix is null.")
            return False

        try:
            # Convert live scene to grayscale for uniform analysis
            scene_gray = cv2.cvtColor(scene_bgr, cv2.COLOR_BGR2GRAY)
            template = self._get_template(template_path)
            if template is None:
                return False

            # Safety check: ensure template isn't larger than the captured screen zone
            if template.shape[0] > scene_gray.shape[0] or template.shape[1] > scene_gray.shape[1]:
                print("[!!] Target template is larger than the captured screen coordinates.")
                return False

            # Run template matching calculation
            result = cv2.matchTemplate(scene_gray, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            print(f"Pattern Matching Analysis: Confidence score is {max_val:.4f} (Required: {threshold})")
            if max_val >= threshold:
                return True
            else:
                self._save_failed_match(scene_bgr, template_path, max_loc, template.shape, max_val)
                return False

        except Exception as e:
            print(f"[!!] Template matching execution failed: {e}")
            return False

    def find(self, scene_bgr: np.ndarray, template_path: str, threshold: float = 0.8) -> tuple[int, int] | None:
        """
        Returns the (x, y) coordinates of the center of the matched template, or None if not found.
        """
        if scene_bgr is None:
            print("[CV] Scene is None")
            return None

        try:
            scene_gray = cv2.cvtColor(scene_bgr, cv2.COLOR_BGR2GRAY)
            template = self._get_template(template_path)
            if template is None:
                print(f"[CV] Template {template_path} is None")
                return None

            if template.shape[0] > scene_gray.shape[0] or template.shape[1] > scene_gray.shape[1]:
                print("[CV] Template is larger than scene")
                return None

            result = cv2.matchTemplate(scene_gray, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val >= threshold:
                # max_loc is the top-left corner
                h, w = template.shape
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                return (center_x, center_y)
            else:
                self._save_failed_match(scene_bgr, template_path, max_loc, template.shape, max_val)
                return None
        except Exception:
            return None

    def match_best(self, scene_bgr: np.ndarray, candidates: list[tuple[any, str]], threshold: float = 0.8) -> tuple[any, float] | None:
        """
        Evaluates a list of (identifier, template_path) candidates against scene_bgr.
        Orders matches by confidence score descending.
        Returns (identifier, score) for the highest-scoring candidate that meets or exceeds the threshold.
        Other candidates below the threshold or lower than the winning score are ignored.
        """
        if scene_bgr is None or not candidates:
            return None

        try:
            scene_gray = cv2.cvtColor(scene_bgr, cv2.COLOR_BGR2GRAY)
            results = []

            for item_id, template_path in candidates:
                template = self._get_template(template_path)
                if template is None:
                    continue

                if template.shape[0] > scene_gray.shape[0] or template.shape[1] > scene_gray.shape[1]:
                    continue

                res = cv2.matchTemplate(scene_gray, template, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                results.append((item_id, max_val, template_path, max_loc, template.shape))

            if not results:
                return None

            # Sort by confidence score descending
            results.sort(key=lambda r: r[1], reverse=True)

            best_id, best_score, best_path, best_loc, best_shape = results[0]
            print(f"[CV] Best match candidate: '{best_id}' with score {best_score:.4f} (Required: {threshold})")

            if best_score >= threshold:
                return (best_id, best_score)
            else:
                self._save_failed_match(scene_bgr, best_path, best_loc, best_shape, best_score)
                return None
        except Exception as e:
            print(f"[CV] match_best failed: {e}")
            return None