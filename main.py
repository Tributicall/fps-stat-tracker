from kivy.app import App
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ListProperty
import sys
import os
from statistics import mean, stdev
from datetime import datetime

from FPSStatTracker import FPSStatTracker, GAME_MODES

TEAM_SIZES = {
    "Solo": 1,
    "Duo": 2,
    "Trio": 3,
    "Quads": 4
}

# Call of Duty inspired theme
COD_BG_COLOR = [0.05, 0.08, 0.1, 1]        # Very dark military green/black
COD_TEXT_COLOR = [0.9, 0.85, 0.6, 1]       # Military tan/cream
COD_ACCENT_COLOR = [1.0, 0.6, 0.0, 1]      # Orange (like COD UI highlights)
COD_INPUT_BG = [0.1, 0.15, 0.12, 1]        # Darker green for inputs
COD_BUTTON_COLOR = [0.2, 0.4, 0.2, 1]      # Military green for buttons

class MatchLabel(ButtonBehavior, Label):
    pass

class MainTabs(TabbedPanel):
    tab_bg_color = ListProperty(COD_BG_COLOR)
    tab_text_color = ListProperty(COD_TEXT_COLOR)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.do_default_tab = False
        self.tracker = FPSStatTracker()
        self.bg_color = COD_BG_COLOR[:]
        self.text_color = COD_TEXT_COLOR[:]
        self.accent_color = COD_ACCENT_COLOR[:]
        self.input_bg_color = COD_INPUT_BG[:]
        self.button_color = COD_BUTTON_COLOR[:]
        Window.clearcolor = tuple(self.bg_color)

        self.selected_mode = "ALL"
        self.selected_team_size = "ALL"

        # --- Personal Stats Tab ---
        stats_tab = TabbedPanelItem(text='Personal Stats')
        stats_tab.add_widget(self.build_stats_tab())
        self.add_widget(stats_tab)

        # --- History Tab ---
        history_tab = TabbedPanelItem(text='History')
        history_tab.add_widget(self.build_history_tab())
        self.add_widget(history_tab)

        # --- Add Match Tab ---
        add_tab = TabbedPanelItem(text='Add Match')
        add_tab.add_widget(self.build_add_tab())
        self.add_widget(add_tab)

        # --- Leaderboard Tab ---
        leaderboard_tab = TabbedPanelItem(text='Leaderboard')
        leaderboard_tab.add_widget(self.build_leaderboard_tab())
        self.add_widget(leaderboard_tab)

        # --- Settings Tab ---
        settings_tab = TabbedPanelItem(text='Settings')
        settings_tab.add_widget(self.build_settings_tab())
        self.add_widget(settings_tab)

        self.bind(tab_text_color=self.update_tab_colors)
        self.update_tab_colors()

    def update_tab_colors(self, *args):
        for tab in self.tab_list:
            tab.color = self.tab_text_color

    # --- Personal Stats Tab ---
    def build_stats_tab(self):
        scroll = ScrollView(size_hint=(1, 1))
        box = BoxLayout(orientation='vertical', padding=[10, 20, 10, 10], spacing=10, size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))

        self.stats_header_label = Label(
            text="PERSONAL STATS",
            halign="left", valign="middle",
            size_hint_y=None, height=40, color=self.accent_color,
            font_size=20, bold=True
        )
        box.add_widget(self.stats_header_label)

        self.stats_player_label = Label(
            text=f"OPERATOR: {self.tracker.player_name}",
            halign="left", valign="middle",
            size_hint_y=None, height=32, color=self.text_color,
            font_size=16, bold=True
        )
        box.add_widget(self.stats_player_label)

        filter_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=40, spacing=10)
        self.mode_spinner_stats = Spinner(
            text="ALL",
            values=["ALL"] + list(GAME_MODES),
            size_hint_x=0.5,
            background_color=self.input_bg_color,
            color=self.text_color
        )
        self.mode_spinner_stats.bind(text=self.on_stats_mode_change)
        self.mode_label_stats = Label(text="GAME MODE:", color=self.text_color, size_hint_x=0.3)
        filter_box.add_widget(self.mode_label_stats)
        filter_box.add_widget(self.mode_spinner_stats)
        self.team_spinner_stats = Spinner(
            text="ALL",
            values=["ALL"] + list(TEAM_SIZES.keys()),
            size_hint_x=0.5,
            background_color=self.input_bg_color,
            color=self.text_color
        )
        self.team_spinner_stats.bind(text=self.on_stats_mode_change)
        self.team_label_stats = Label(text="TEAM SIZE:", color=self.text_color, size_hint_x=0.3)
        filter_box.add_widget(self.team_label_stats)
        filter_box.add_widget(self.team_spinner_stats)
        box.add_widget(filter_box)

        stats_grid = GridLayout(cols=2, spacing=8, size_hint_y=None)
        stats_grid.bind(minimum_height=stats_grid.setter('height'))
        self.stat_labels = {}
        self.stat_label_widgets = []
        stat_names = [
            ("TOTAL KILLS", "kills"),
            ("TOTAL DEATHS", "deaths"),
            ("K/D RATIO", "kdr"),
            ("MATCHES PLAYED", "matches"),
            ("VICTORIES", "wins"),
            ("AVG PLACEMENT", "avg_placement"),
            ("WIN PROBABILITY", "win_chance")
        ]
        for label, key in stat_names:
            stat_label = Label(text=f"{label}:", color=self.accent_color, bold=True, size_hint_y=None, height=30, halign="left", valign="middle")
            stats_grid.add_widget(stat_label)
            val = Label(text="-", color=self.text_color, size_hint_y=None, height=30, halign="left", valign="middle")
            stats_grid.add_widget(val)
            self.stat_labels[key] = val
            self.stat_label_widgets.append(stat_label)
        stats_grid.height = 30 * len(stat_names)
        stats_grid.size_hint_y = None
        box.add_widget(stats_grid)

        box.add_widget(Widget(size_hint_y=None, height=20))

        pb_box = BoxLayout(orientation='vertical', size_hint_y=None, padding=[8, 8, 8, 8], spacing=2)
        pb_box.size_hint_x = 1
        pb_box.height = 38 + 24 * len(GAME_MODES)
        self.pb_header_label = Label(text="PERSONAL BEST KILLS", color=self.accent_color, bold=True, size_hint_y=None, height=30, halign="left", valign="middle")
        pb_box.add_widget(self.pb_header_label)
        self.pb_labels = {}
        for mode in GAME_MODES:
            lbl = Label(text=f"PB {mode}: -", color=self.text_color, size_hint_y=None, height=24, halign="left", valign="middle")
            lbl.text_size = (None, None)
            pb_box.add_widget(lbl)
            self.pb_labels[mode] = lbl
        box.add_widget(pb_box)

        scroll.add_widget(box)
        self.stats_tab_box = box
        self.pb_box = pb_box
        self.update_stats_tab()
        return scroll

    def on_stats_mode_change(self, spinner, value):
        self.selected_mode = self.mode_spinner_stats.text
        self.selected_team_size = self.team_spinner_stats.text
        self.update_stats_tab()

    def build_history_tab(self):
        # FIXED: Use simple ScrollView with BoxLayout - no nested ScrollViews
        scroll = ScrollView(size_hint=(1, 1))
        self.history_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=4, padding=10)
        self.history_box.bind(minimum_height=self.history_box.setter('height'))
        scroll.add_widget(self.history_box)
        self.update_history()
        return scroll

    def build_add_tab(self):
        scroll = ScrollView(size_hint=(1, 1))
        box = BoxLayout(orientation='vertical', padding=10, spacing=10, size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))
        
        # Header
        header = Label(text="MISSION DEBRIEF", color=self.accent_color, bold=True, size_hint_y=None, height=40, font_size=18)
        box.add_widget(header)
        
        grid = GridLayout(cols=2, spacing=8, size_hint_y=None, height=200)
        grid.add_widget(Label(text="KILLS:", color=self.text_color, bold=True))
        self.kills_input = TextInput(hint_text="Kills", input_filter='int', background_color=self.input_bg_color, foreground_color=self.text_color)
        grid.add_widget(self.kills_input)
        grid.add_widget(Label(text="DEATHS:", color=self.text_color, bold=True))
        self.deaths_input = TextInput(hint_text="Deaths", input_filter='int', background_color=self.input_bg_color, foreground_color=self.text_color)
        grid.add_widget(self.deaths_input)
        grid.add_widget(Label(text="PLACEMENT:", color=self.text_color, bold=True))
        self.placement_input = TextInput(hint_text="Placement", input_filter='int', background_color=self.input_bg_color, foreground_color=self.text_color)
        grid.add_widget(self.placement_input)
        grid.add_widget(Label(text="MODE:", color=self.text_color, bold=True))
        self.mode_spinner = Spinner(text=GAME_MODES[0], values=GAME_MODES, background_color=self.input_bg_color, color=self.text_color)
        grid.add_widget(self.mode_spinner)
        grid.add_widget(Label(text="SQUAD SIZE:", color=self.text_color, bold=True))
        self.team_spinner = Spinner(text="Quads", values=list(TEAM_SIZES.keys()), background_color=self.input_bg_color, color=self.text_color)
        grid.add_widget(self.team_spinner)
        box.add_widget(grid)
        add_btn = Button(text="DEPLOY MATCH DATA", size_hint_y=None, height=48, background_color=self.button_color, color=self.text_color, font_size=16, bold=True)
        add_btn.bind(on_press=self.add_match)
        box.add_widget(add_btn)
        scroll.add_widget(box)
        self.add_tab_box = box
        self.add_tab_labels = [child for child in grid.children if isinstance(child, Label)]
        return scroll

    def build_leaderboard_tab(self):
        scroll = ScrollView(size_hint=(1, 1))
        box = BoxLayout(orientation='vertical', padding=10, spacing=10, size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))
        
        # Header
        header = Label(text="LEADERBOARD", color=self.accent_color, bold=True, size_hint_y=None, height=40, font_size=18)
        box.add_widget(header)
        
        self.leaderboard_view = ScrollView(size_hint=(1,1))
        self.leaderboard_label = Label(size_hint_y=None, halign="left", valign="top", color=self.text_color, font_size=14)
        self.leaderboard_label.bind(texture_size=self._update_leaderboard_height)
        self.leaderboard_view.add_widget(self.leaderboard_label)
        box.add_widget(self.leaderboard_view)
        scroll.add_widget(box)
        self.leaderboard_tab_box = box
        self.update_leaderboard()
        return scroll

    def build_settings_tab(self):
        scroll = ScrollView(size_hint=(1, 1))
        box = BoxLayout(orientation='vertical', padding=10, spacing=20, size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))

        # Header
        header = Label(text="OPERATOR SETTINGS", color=self.accent_color, bold=True, size_hint_y=None, height=40, font_size=18)
        box.add_widget(header)

        # Player name section
        self.player_input = TextInput(text=self.tracker.player_name, hint_text="Enter Operator Name", size_hint_y=None, height=40, background_color=self.input_bg_color, foreground_color=self.text_color)
        self.player_input.bind(text=self.on_player_name)
        label_player = Label(text="OPERATOR NAME:", color=self.text_color, bold=True, size_hint_y=None, height=30)
        box.add_widget(label_player)
        box.add_widget(self.player_input)
        
        # Add spacing
        box.add_widget(Widget(size_hint_y=None, height=20))
        
        # Reset section
        reset_header = Label(text="DANGER ZONE", color=[1.0, 0.3, 0.0, 1], bold=True, size_hint_y=None, height=30, font_size=16)
        box.add_widget(reset_header)
        
        reset_warning = Label(
            text="WARNING: This action will permanently delete\nall mission records and operator statistics.\nThis operation cannot be undone.",
            color=[1.0, 0.5, 0.0, 1],
            size_hint_y=None,
            height=60,
            halign="center",
            valign="middle"
        )
        reset_warning.bind(size=reset_warning.setter('text_size'))
        box.add_widget(reset_warning)
        
        # Reset button
        reset_btn = Button(
            text="ABANDON ALL MISSIONS", 
            size_hint_y=None, 
            height=48, 
            background_color=[0.8, 0.1, 0.1, 1],  # Red military color
            color=self.text_color, 
            font_size=14, 
            bold=True
        )
        reset_btn.bind(on_press=self.show_reset_confirmation)
        box.add_widget(reset_btn)
        
        # Add spacing
        box.add_widget(Widget(size_hint_y=None, height=20))
        
        # Theme info
        theme_info = Label(
            text="THEME: Call of Duty Military\nColors: Military Green & Orange\nOptimized for tactical operations",
            color=self.text_color,
            size_hint_y=None,
            height=80,
            halign="left",
            valign="middle"
        )
        theme_info.bind(size=theme_info.setter('text_size'))
        box.add_widget(theme_info)
        
        # Version info
        version_info = Label(
            text="FPS STAT TRACKER v1.0\nDeveloped for Professional Gaming",
            color=self.accent_color,
            size_hint_y=None,
            height=60,
            halign="center",
            valign="middle"
        )
        version_info.bind(size=version_info.setter('text_size'))
        box.add_widget(version_info)

        scroll.add_widget(box)
        return scroll

    def show_reset_confirmation(self, instance):
        """Show military-style confirmation dialog for resetting stats"""
        content = BoxLayout(orientation='vertical', spacing=15, padding=20)
        
        # Warning icon/header
        warning_header = Label(
            text="⚠️ MISSION ABORT CONFIRMATION ⚠️",
            color=[1.0, 0.3, 0.0, 1],
            bold=True,
            size_hint_y=None,
            height=40,
            font_size=16
        )
        content.add_widget(warning_header)
        
        # Main warning message
        warning_msg = Label(
            text="ATTENTION OPERATOR!\n\nYou are about to ABANDON ALL MISSIONS\nand WIPE your service record.\n\nThis will permanently delete:\n• All mission history\n• Combat statistics\n• Personal best records\n• Win/loss data\n\nThis action is IRREVERSIBLE!",
            color=self.text_color,
            size_hint_y=None,
            height=200,
            halign="center",
            valign="middle"
        )
        warning_msg.bind(size=warning_msg.setter('text_size'))
        content.add_widget(warning_msg)
        
        # Confirmation question
        confirm_question = Label(
            text="Are you sure you want to proceed?",
            color=self.accent_color,
            bold=True,
            size_hint_y=None,
            height=30,
            font_size=14
        )
        content.add_widget(confirm_question)
        
        # Button box
        btn_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        # Cancel button (safe option)
        cancel_btn = Button(
            text="ABORT OPERATION\n(Keep Data Safe)", 
            background_color=self.button_color,
            color=self.text_color,
            bold=True
        )
        
        # Confirm button (dangerous option)
        confirm_btn = Button(
            text="CONFIRM ABANDON\n(Delete Everything)", 
            background_color=[0.8, 0.1, 0.1, 1],
            color=[1.0, 1.0, 1.0, 1],
            bold=True
        )
        
        btn_box.add_widget(cancel_btn)
        btn_box.add_widget(confirm_btn)
        content.add_widget(btn_box)
        
        # Create popup
        popup = Popup(
            title="MISSION CONTROL - CRITICAL WARNING",
            content=content,
            size_hint=(0.9, 0.8),
            auto_dismiss=False  # Prevent accidental dismissal
        )
        
        def cancel_reset(instance):
            popup.dismiss()
        
        def confirm_reset(instance):
            # Reset all data
            self.tracker.reset_stats()
            
            # Update all UI elements
            self.update_stats_tab()
            self.update_history()
            self.update_leaderboard()
            
            # Clear player name input
            self.player_input.text = ""
            
            popup.dismiss()
            
            # Show success message
            self.show_reset_complete()
        
        cancel_btn.bind(on_press=cancel_reset)
        confirm_btn.bind(on_press=confirm_reset)
        
        popup.open()

    def show_reset_complete(self):
        """Show confirmation that reset was completed"""
        content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        
        success_header = Label(
            text="✅ MISSION ABORT COMPLETE",
            color=[0.0, 1.0, 0.0, 1],
            bold=True,
            size_hint_y=None,
            height=40,
            font_size=16
        )
        content.add_widget(success_header)
        
        success_msg = Label(
            text="All mission records have been successfully purged.\nOperator status reset to ROOKIE.\n\nReady for new deployment.",
            color=self.text_color,
            size_hint_y=None,
            height=80,
            halign="center",
            valign="middle"
        )
        success_msg.bind(size=success_msg.setter('text_size'))
        content.add_widget(success_msg)
        
        ok_btn = Button(
            text="ACKNOWLEDGE", 
            size_hint_y=None, 
            height=40,
            background_color=self.button_color,
            color=self.text_color,
            bold=True
        )
        content.add_widget(ok_btn)
        
        popup = Popup(
            title="OPERATION SUCCESSFUL",
            content=content,
            size_hint=(0.6, 0.4)
        )
        
        ok_btn.bind(on_press=popup.dismiss)
        popup.open()

    # --- Logic ---

    def on_player_name(self, instance, value):
        self.tracker.set_player_name(value)
        self.stats_player_label.text = f"OPERATOR: {value}"

    def add_match(self, instance):
        try:
            kills = int(self.kills_input.text)
            deaths = int(self.deaths_input.text)
            placement = int(self.placement_input.text)
            mode = self.mode_spinner.text
            team_size = TEAM_SIZES[self.team_spinner.text]
        except Exception:
            print("DEBUG: Invalid input for match. Not adding.")
            return
        print(f"DEBUG: Adding match: kills={kills}, deaths={deaths}, placement={placement}, mode={mode}, team_size={team_size}")
        self.tracker.add_match(kills, deaths, placement, mode, team_size=team_size)
        print("DEBUG: Matches after adding:", len(self.tracker.matches))
        self.kills_input.text = ""
        self.deaths_input.text = ""
        self.placement_input.text = ""
        self.update_stats_tab()
        self.update_history()
        self.update_leaderboard()

    def update_stats_tab(self):
        matches = self.tracker.matches
        if self.selected_mode != "ALL":
            matches = [m for m in matches if m.mode == self.selected_mode]
        if self.selected_team_size != "ALL":
            matches = [m for m in matches if m.team_size == TEAM_SIZES[self.selected_team_size]]
        kills = sum(m.kills for m in matches)
        deaths = sum(m.deaths for m in matches)
        matches_count = len(matches)
        kdr = kills / deaths if deaths > 0 else float(kills)
        wins = sum(1 for m in matches if m.placement == 1)
        avg_placement = sum(m.placement for m in matches) / matches_count if matches_count > 0 else 0
        self.stats_player_label.text = f"OPERATOR: {self.tracker.player_name if self.tracker.player_name else 'UNKNOWN'}"
        self.stat_labels["kills"].text = str(kills)
        self.stat_labels["deaths"].text = str(deaths)
        self.stat_labels["kdr"].text = f"{kdr:.2f}"
        self.stat_labels["matches"].text = str(matches_count)
        self.stat_labels["wins"].text = str(wins)
        self.stat_labels["avg_placement"].text = str(int(round(avg_placement))) if matches_count > 0 else "-"
        win_chance, left = self.advanced_win_chance_personal(matches)
        if win_chance is not None:
            self.stat_labels["win_chance"].text = f"{win_chance:.1f}%"
        else:
            self.stat_labels["win_chance"].text = f"Need {left} more matches"
        for mode in GAME_MODES:
            pb = max((m.kills for m in self.tracker.matches if m.mode == mode), default=0)
            self.pb_labels[mode].text = f"PB {mode}: {pb}"

    def advanced_win_chance_personal(self, matches):
        MIN_REQUIRED_MATCHES = 10
        RECENT_WEIGHT = 0.7
        CONSISTENCY_WEIGHT = 0.15
        DEFAULT_LOBBY_SIZE = 150
        TEAM_SIZE = 4

        if len(matches) < MIN_REQUIRED_MATCHES:
            return None, MIN_REQUIRED_MATCHES - len(matches)

        recent_matches = matches[-10:]
        recent_wins = sum(1 for m in recent_matches if m.placement == 1)
        recent_winrate = recent_wins / len(recent_matches)
        total_wins = sum(1 for m in matches if m.placement == 1)
        total_winrate = total_wins / len(matches)
        placements = [m.placement for m in matches]
        if len(placements) > 1:
            placement_stdev = stdev(placements)
            placement_mean = mean(placements)
            consistency_score = max(0, 1 - (placement_stdev / (placement_mean + 1)))
        else:
            consistency_score = 0.5
        streak = 0
        for m in reversed(matches):
            if m.placement == 1:
                streak += 1
            else:
                break
        streak_penalty = min(0.25, streak * 0.05)
        avg_lobby = mean(getattr(m, "lobby_size", DEFAULT_LOBBY_SIZE) for m in matches)
        avg_team = mean(getattr(m, "team_size", TEAM_SIZE) for m in matches)
        base_chance = avg_team / avg_lobby
        pred = (
            RECENT_WEIGHT * recent_winrate +
            (1 - RECENT_WEIGHT) * total_winrate +
            CONSISTENCY_WEIGHT * consistency_score +
            base_chance
        ) / (1 + CONSISTENCY_WEIGHT)
        pred = pred * (1 - streak_penalty)
        pred = max(base_chance, min(pred, 0.95))
        return round(pred * 100, 2), 0

    def update_history(self):
        # FIXED: Simple history update using BoxLayout
        self.history_box.clear_widgets()
        matches = self.tracker.matches
        print("DEBUG: Number of matches loaded in history:", len(matches))
        
        # Add header
        header = Label(
            text="MISSION HISTORY",
            color=self.accent_color,
            bold=True,
            size_hint_y=None,
            height=40,
            font_size=16
        )
        self.history_box.add_widget(header)
        
        if not matches:
            no_matches_label = Label(
                text="No missions completed yet.\nDeploy your first match data.",
                color=self.text_color,
                size_hint_y=None,
                height=60,
                halign="center",
                valign="middle"
            )
            no_matches_label.bind(size=no_matches_label.setter('text_size'))
            self.history_box.add_widget(no_matches_label)
            return
        
        # REVERSE the matches list to show newest first
        reversed_matches = list(reversed(matches))
        
        # Add each match as a label
        for idx, m in enumerate(reversed_matches):
            # Calculate the original match number (total matches - current index)
            match_num = len(matches) - idx
            text = f"MISSION {match_num}: {m.timestamp[:10]} | {m.mode} | Squad: {m.team_size} | Rank: #{m.placement} | K: {m.kills} | D: {m.deaths}"
            match_label = Label(
                text=text, 
                size_hint_y=None, 
                height=35, 
                color=self.text_color,
                halign="left",
                valign="middle",
                font_size=12
            )
            # Enable text wrapping
            match_label.bind(size=match_label.setter('text_size'))
            self.history_box.add_widget(match_label)
        
        print(f"DEBUG: Added {len(matches)} match labels to history_box")

    def edit_match_popup(self, match_index):
        m = self.tracker.matches[match_index]
        content = BoxLayout(orientation='vertical', spacing=8, padding=8)
        kills_input = TextInput(text=str(m.kills), hint_text="Kills", input_filter='int')
        deaths_input = TextInput(text=str(m.deaths), hint_text="Deaths", input_filter='int')
        placement_input = TextInput(text=str(m.placement), hint_text="Placement", input_filter='int')
        mode_spinner = Spinner(text=m.mode, values=GAME_MODES)
        team_spinner = Spinner(text={v:k for k,v in TEAM_SIZES.items()}[m.team_size], values=list(TEAM_SIZES.keys()))
        btn_box = BoxLayout(size_hint_y=None, height=40, spacing=8)
        save_btn = Button(text="Save")
        delete_btn = Button(text="Delete", background_color=(1,0.2,0.2,1))
        btn_box.add_widget(save_btn)
        btn_box.add_widget(delete_btn)
        content.add_widget(Label(text="Edit Match"))
        content.add_widget(kills_input)
        content.add_widget(deaths_input)
        content.add_widget(placement_input)
        content.add_widget(mode_spinner)
        content.add_widget(team_spinner)
        content.add_widget(btn_box)
        popup = Popup(title="Edit Match", content=content, size_hint=(0.8, 0.7))

        def save_changes(instance):
            try:
                m.kills = int(kills_input.text)
                m.deaths = int(deaths_input.text)
                m.placement = int(placement_input.text)
                m.mode = mode_spinner.text
                m.team_size = TEAM_SIZES[team_spinner.text]
                self.tracker.save_history()
                self.update_stats_tab()
                self.update_history()
                self.update_leaderboard()
                popup.dismiss()
            except Exception:
                pass

        def delete_match(instance):
            del self.tracker.matches[match_index]
            self.tracker.save_history()
            self.update_stats_tab()
            self.update_history()
            self.update_leaderboard()
            popup.dismiss()

        save_btn.bind(on_press=save_changes)
        delete_btn.bind(on_press=delete_match)
        popup.open()

    def update_leaderboard(self):
        players = {}
        for m in self.tracker.matches:
            name = self.tracker.player_name if self.tracker.player_name else "UNKNOWN"
            if name not in players:
                players[name] = {'kills': 0, 'deaths': 0, 'matches': 0, 'wins': 0}
            players[name]['kills'] += m.kills
            players[name]['deaths'] += m.deaths
            players[name]['matches'] += 1
            if m.placement == 1:
                players[name]['wins'] += 1
        leaderboard = []
        for name, stats in players.items():
            kdr = stats['kills'] / stats['deaths'] if stats['deaths'] > 0 else stats['kills']
            leaderboard.append((name, stats['kills'], stats['deaths'], stats['matches'], stats['wins'], kdr))
        leaderboard.sort(key=lambda x: x[5], reverse=True)
        lines = ["OPERATOR      KILLS  DEATHS  MATCHES  WINS  K/D"]
        lines.append("=" * 50)
        for name, kills, deaths, matches, wins, kdr in leaderboard:
            lines.append(f"{name:12} {kills:5}  {deaths:6}  {matches:7}  {wins:4}  {kdr:.2f}")
        self.leaderboard_label.text = "\n".join(lines)
        self.leaderboard_label.color = self.text_color
        self.leaderboard_label.texture_update()

    def _update_history_height(self, instance, value):
        pass  # Not needed with BoxLayout

    def _update_leaderboard_height(self, instance, value):
        self.leaderboard_label.height = self.leaderboard_label.texture_size[1]

class FPSStatApp(App):
    def build(self):
        return MainTabs()

if __name__ == "__main__":
    FPSStatApp().run()