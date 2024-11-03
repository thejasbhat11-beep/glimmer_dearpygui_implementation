import dearpygui.dearpygui as dpg
from .brightness_controller import BrightnessController
import threading
import time

class UI:
    def __init__(self):
        self.controller = BrightnessController()
        self.running = True
        self.icon_path = "icons/glimmerlogo.png"
        self.font_path = "fonts/OpenSans-Regular.ttf"
        self.window_visible = True
        self.needs_pause_update = False
        self.theme = "Outdoor"  # Default theme
        print("UI initialized")

    def setup_theme(self):
        """Set up the application theme."""
        print("Setting up theme...")
        with dpg.theme() as global_theme:
            with dpg.theme_component(dpg.mvAll):
                # Window styling
                dpg.add_theme_color(dpg.mvThemeCol_WindowBg, (25, 3, 35))
                dpg.add_theme_color(dpg.mvThemeCol_TitleBg, (45, 10, 60))
                dpg.add_theme_color(dpg.mvThemeCol_TitleBgActive, (70, 20, 90))
                dpg.add_theme_color(dpg.mvThemeCol_TitleBgCollapsed, (40, 8, 50))
                
                # Button styling
                dpg.add_theme_color(dpg.mvThemeCol_Button, (140, 60, 180, 200))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (160, 80, 200, 220))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (180, 100, 220, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (50, 50, 50, 255))
                
                # Slider styling
                dpg.add_theme_color(dpg.mvThemeCol_SliderGrab, (200, 100, 255, 200))
                dpg.add_theme_color(dpg.mvThemeCol_SliderGrabActive, (220, 120, 255, 255))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBg, (50, 15, 65, 200))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, (60, 20, 75, 220))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, (70, 25, 85, 255))
                
                # Text styling
                dpg.add_theme_color(dpg.mvThemeCol_Text, (240, 240, 245))
                
                # Additional styling
                dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 8)
                dpg.add_theme_style(dpg.mvStyleVar_GrabRounding, 8)
                dpg.add_theme_style(dpg.mvStyleVar_WindowRounding, 10)
                dpg.add_theme_style(dpg.mvStyleVar_WindowTitleAlign, 0.5, 0.5)
                dpg.add_theme_style(dpg.mvStyleVar_WindowPadding, 15, 15)
                dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, 8, 8)

        dpg.bind_theme(global_theme)
        print("Theme setup complete")

    def set_theme(self, theme):
        """Set the brightness range based on selected theme and update UI."""
        print(f"Setting theme to {theme}")
        self.theme = theme
        if theme == "Outdoor":
            max_brightness, min_brightness = 100, 50
            dpg.configure_item("outdoor_button")  # Darker to show selection
            dpg.configure_item("indoor_button")  # Reset other button to default color
        else:
            max_brightness, min_brightness = 50, 10
            dpg.configure_item("indoor_button")
            dpg.configure_item("outdoor_button")

        dpg.set_value(self.max_brightness_slider, max_brightness)
        dpg.set_value(self.min_brightness_slider, min_brightness)
        self.controller.set_max_brightness(max_brightness)
        self.controller.set_min_brightness(min_brightness)

    def show_window(self):
        dpg.show_item("primary_window")
    
    def center_align(self, sender, app_data):
        window_width = dpg.get_item_width("primary_window")
        
        # Calculate half the remaining space on either side of the group
        button_group_width = 300  # Total width of the buttons (150 each)
        text_width = dpg.get_text_size("Glimmer")[0]  # Width of the "Glimmer" text
        
        button_spacer_width = max((window_width - button_group_width - 50) // 2, 0)
        text_spacer_width = max((window_width - text_width - 50) // 2, 0)

        # Set spacer widths dynamically
        dpg.configure_item("button_spacer1", width=button_spacer_width)
        dpg.configure_item("button_spacer2", width=button_spacer_width)
        dpg.configure_item("text_spacer", width=text_spacer_width)

    def on_min_brightness_change(self, sender, value):
        """Handle minimum brightness slider changes"""
        max_value = dpg.get_value(self.max_brightness_slider)
        if value > max_value:
            value = max_value
            dpg.set_value(self.min_brightness_slider, value)
        self.controller.set_min_brightness(value)

    def on_max_brightness_change(self, sender, value):
        """Handle maximum brightness slider changes"""
        min_value = dpg.get_value(self.min_brightness_slider)
        if value < min_value:
            value = min_value
            dpg.set_value(self.max_brightness_slider, value)
        self.controller.set_max_brightness(value)

    def create_window(self):
        """Create the main application window."""
        dpg.create_context()
        dpg.create_viewport(
            title="Glimmer",
            width=500,
            height=600,
            min_width=400,
            min_height=500
        )

        # Register the font
        with dpg.font_registry():
            default_font = dpg.add_font(self.font_path, size=20)

        # Create the primary window
        with dpg.window(label="Glimmer", tag="primary_window", no_collapse=True):
            # Title text with horizontal centering
            with dpg.group(horizontal=True):
                dpg.add_spacer(tag="text_spacer", width=0)
                dpg.add_text("Glimmer", color=(230, 180, 255))

            dpg.add_spacer(height=20)  # Vertical space

            with dpg.group(horizontal=True):
                dpg.add_spacer(tag="button_spacer1", width=0)
                dpg.add_button(
                    label="Outdoor",
                    callback=lambda: self.set_theme("Outdoor"),
                    tag="outdoor_button",
                    width=150,
                    height=45
                )
                dpg.add_button(
                    label="Indoor",
                    callback=lambda: self.set_theme("Indoor"),
                    tag="indoor_button",
                    width=150,
                    height=45
                )

            # Center-aligned buttons group
            with dpg.group(horizontal=True):
                dpg.add_spacer(tag="button_spacer2", width=0)
                dpg.add_button(
                    label="Pause",
                    callback=self.toggle_pause,
                    tag="pause_button_main",
                    width=150,
                    height=45
                )
                dpg.add_button(
                    label="Minimize",
                    width=150,
                    height=45,
                    tag="minimize_button_main"
                )
            
            dpg.add_spacer(height=10)
            
            # Sensitivity section
            self.sensitifity_heading = dpg.add_text("Sensitivity", color=(230, 180, 255))
            self.sensitivity_slider = dpg.add_slider_int(
                default_value=7,
                min_value=1,
                max_value=10,
                callback=lambda s, a: self.controller.set_sensitivity(a),
                width=-1,
                show=True
            )
            
            dpg.add_spacer(height=10)

            # Maximum brightness section
            self.max_brightness_heading = dpg.add_text("Maximum Brightness", color=(230, 180, 255))
            self.max_brightness_slider = dpg.add_slider_int(
                default_value=80,
                min_value=0,
                max_value=100,
                callback=self.on_max_brightness_change,
                width=-1,
                show=True
            )

            dpg.add_spacer(height=10)

            # Minimum brightness section
            self.min_brightness_heading = dpg.add_text("Minimum Brightness", color=(230, 180, 255))
            self.min_brightness_slider = dpg.add_slider_int(
                default_value=20,
                min_value=0,
                max_value=100,
                callback=self.on_min_brightness_change,
                width=-1,
                show=True
            )

            # Manual brightness section, initially hidden
            self.manual_brightness_heading = dpg.add_text("Manual Brightness", color=(230, 180, 255), show=False)
            self.manual_brightness_slider = dpg.add_slider_int(
                default_value=80,
                min_value=0,
                max_value=100,
                callback=lambda s, a: self.controller.set_manual_brightness(a),
                width=-1,
                show=False
            )

            dpg.add_spacer(height=20)

            # Status section
            with dpg.collapsing_header(label="Status", default_open=False):
                dpg.add_text("", tag="status_text")
                dpg.add_text("", tag="time_text")
        
        # Create an item handler registry for resizing
        with dpg.item_handler_registry(tag="resize_handler_registry") as registry:
            dpg.add_item_resize_handler(callback=self.center_align)

        # Bind the handler registry to the primary window
        dpg.bind_item_handler_registry("primary_window", "resize_handler_registry")

        # Bind font and set up theme
        dpg.bind_font(default_font)
        self.setup_theme()

        # Set the primary window and show viewport
        dpg.set_primary_window("primary_window", True)
        dpg.setup_dearpygui()
        dpg.show_viewport()

    def toggle_pause(self, sender=None, app_data=None, user_data=None):
        """Toggle the pause state."""
        print("Toggling pause...")
        if not sender:  # If called from update_status
            self.controller.paused = True
        else:  # If called from button click
            self.controller.toggle_pause()
        
        # Update UI
        dpg.set_item_label("pause_button_main", "Resume" if self.controller.paused else "Pause")

        # Hide/show sliders based on pause state
        if self.controller.paused:
            # Hide the existing sliders
            dpg.hide_item(self.sensitifity_heading)
            dpg.hide_item(self.sensitivity_slider)
            dpg.hide_item(self.max_brightness_heading)
            dpg.hide_item(self.max_brightness_slider)
            dpg.hide_item(self.min_brightness_heading)
            dpg.hide_item(self.min_brightness_slider)
            # Show manual brightness slider
            dpg.show_item(self.manual_brightness_heading)
            dpg.show_item(self.manual_brightness_slider)
            # Update manual brightness slider to current system brightness
            current_brightness = self.controller.last_system_brightness
            dpg.set_value(self.manual_brightness_slider, current_brightness)
        else:
            # Show the existing sliders
            dpg.show_item(self.sensitifity_heading)
            dpg.show_item(self.sensitivity_slider)
            dpg.show_item(self.max_brightness_heading)
            dpg.show_item(self.max_brightness_slider)
            dpg.show_item(self.min_brightness_heading)
            dpg.show_item(self.min_brightness_slider)
            # Hide manual brightness slider
            dpg.hide_item(self.manual_brightness_heading)
            dpg.hide_item(self.manual_brightness_slider)

    def update_status(self):
        """Update the status display continuously."""
        while self.running:
            avg_brightness, target_brightness = self.controller.adjust_brightness()
            
            if target_brightness is not None:
                if self.controller.paused:
                    # Update manual brightness slider when system brightness changes
                    dpg.set_value(self.manual_brightness_slider, target_brightness)
                    self.needs_pause_update = True
                else:
                    status_text = (
                        f"Average Screen Brightness: {avg_brightness:.1f}\n"
                        f"Target Brightness: {target_brightness:.1f}%\n"
                    )
                    dpg.set_value("status_text", status_text)
            
            time.sleep(1)

    def run(self):
        # Start update thread
        update_thread = threading.Thread(target=self.update_status)
        update_thread.daemon = True
        update_thread.start()

        # Create and show main window
        self.create_window()
        
        # Main application loop
        while dpg.is_dearpygui_running() and self.running:
            if self.needs_pause_update:
                self.toggle_pause()  # Update UI in the main thread
                self.needs_pause_update = False
            dpg.render_dearpygui_frame()

        # Cleanup
        self.running = False
        dpg.destroy_context()