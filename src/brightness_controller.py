import cv2
import numpy as np
from PIL import ImageGrab
import screen_brightness_control as sbc

class BrightnessController:
    def __init__(self):
        self.paused = False
        self.sensitivity = 7
        self.max_brightness = 80  # 0-100
        self.min_brightness = 20  # Default minimum brightness
        self.last_system_brightness = sbc.get_brightness()[0]  # Store initial brightness

    def get_average_brightness(self):
        try:
            screen = ImageGrab.grab()
            screen_np = np.array(screen)
            frame = cv2.cvtColor(screen_np, cv2.COLOR_RGB2BGR)
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return gray_frame.mean()
        except Exception as e:
            print(f"Error capturing screen: {e}")
            return None

    def set_manual_brightness(self, target_brightness):
        sbc.set_brightness(target_brightness)
        self.last_system_brightness = target_brightness

    def calculate_target_brightness(self, avg_brightness):
        try:
            res = 1 - (avg_brightness * self.sensitivity / 2550)
            target = res * 100
            # Clamp the target brightness between min and max values
            return max(min(target, self.max_brightness), self.min_brightness)
        except Exception as e:
            print(f"Error calculating target brightness: {e}")
            return None

    def check_system_brightness_changed(self):
        """Check if system brightness was changed externally"""
        current_brightness = sbc.get_brightness()[0]
        if abs(current_brightness - self.last_system_brightness) > 1:  # Allow 1% tolerance
            self.last_system_brightness = current_brightness
            return True, current_brightness
        return False, current_brightness

    def adjust_brightness(self):
        if self.paused:
            return None, None

        # Check for external brightness changes
        brightness_changed, current_brightness = self.check_system_brightness_changed()
        if brightness_changed:
            self.paused = True
            return None, current_brightness

        avg_brightness = self.get_average_brightness()
        if avg_brightness is None:
            return None, None

        target_brightness = self.calculate_target_brightness(avg_brightness)
        if target_brightness is not None:
            sbc.set_brightness(target_brightness)
            self.last_system_brightness = target_brightness
            return avg_brightness, target_brightness

        return None, None

    def set_sensitivity(self, value):
        self.sensitivity = value

    def set_max_brightness(self, value):
        self.max_brightness = value

    def set_min_brightness(self, value):
        self.min_brightness = value

    def toggle_pause(self):
        self.paused = not self.paused
        if not self.paused:
            # Update last system brightness when unpausing
            self.last_system_brightness = sbc.get_brightness()[0]
        return self.paused