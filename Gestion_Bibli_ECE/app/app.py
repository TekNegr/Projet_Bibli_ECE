from .back import *
from .gui import *
import json
import os

class App:
    def __init__(self):
        self.settings = self.load_settings()
        self.back = Backend(self)
        self.GUI = GUI(self)
        # Start the Tkinter main loop
        self.GUI.root.mainloop()

    def load_settings(self):
        settings_path = os.path.join(os.path.dirname(__file__), 'settings.json')
        with open(settings_path, 'r') as f:
            return json.load(f)

    def save_settings(self):
        settings_path = os.path.join(os.path.dirname(__file__), 'settings.json')
        with open(settings_path, 'w') as f:
            json.dump(self.settings, f, indent=2)

    def update_setting(self, section, key, value):
        if section not in self.settings:
            self.settings[section] = {}
        self.settings[section][key] = value
        self.save_settings()
        # Apply changes dynamically
        self.apply_settings()

    def apply_settings(self):
        # Apply GUI settings
        if 'gui' in self.settings:
            gui_settings = self.settings['gui']
            if 'window_size' in gui_settings:
                self.GUI.root.geometry(gui_settings['window_size'])
            if 'title' in self.settings.get('app', {}):
                self.GUI.root.title(self.settings['app']['title'])
            if 'bg_color' in gui_settings:
                self.GUI.root.configure(bg=gui_settings['bg_color'])
            
            # Apply font settings to all widgets if needed
            # This would require traversing all widgets, for simplicity, we can set defaults
        
