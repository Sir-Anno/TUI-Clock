from datetime import datetime

from textual.app import App, ComposeResult
from textual.containers import Container
from textual.events import Resize
from textual.widgets import Footer, Digits, Static


class Clock(Digits):
    def on_mount(self):
        # Update immediately
        self.update_time()

        # Align to the next second boundary
        now = datetime.now()
        delay = 1 - (now.microsecond / 1_000_000)

        self.set_timer(delay, self.start_interval)

    def start_interval(self):
        self.set_interval(1, self.update_time)

    def update_time(self):
        self.update(datetime.now().strftime("%H:%M:%S"))


class MyApp(App):
    CSS_PATH = "App.css"

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+f", "footer", "Footer")
    ]

    def __init__(self):
        super().__init__()
        # Track if the user wants the footer visible
        self.footer_preferred_visible = True

    def compose(self) -> ComposeResult:
        with Container(id="clock-container"):
            yield Clock()
            yield Static("Window too small!", id="small-message")
        yield Footer()

    def check_window_size(self, current_size=None) -> None:
        """Centralized logic using a specific size to avoid 'ghosting' issues."""
        # Use the passed size or fall back to the current app size
        size = current_size or self.size

        clock = self.query_one(Clock)
        footer = self.query_one(Footer)

        # Exact edge-to-edge boundaries
        min_height = 4 if self.footer_preferred_visible else 3
        too_small = size.height < min_height

        if too_small:
            clock.display = False
            footer.display = False
            self.screen.set_class(True, "tiny")
        else:
            clock.display = True
            footer.display = self.footer_preferred_visible
            self.screen.set_class(False, "tiny")

        # Refresh to ensure the layout updates immediately
        self.refresh()

    def on_resize(self, event: Resize) -> None:
        # Pass the event size to ensure the logic isn't 'one frame behind'
        self.check_window_size(event.size)

    async def action_footer(self) -> None:
        footer = self.query_one(Footer)
        # Flip preference only when the user actually presses the key
        self.footer_preferred_visible = not self.footer_preferred_visible

        # Only apply if we aren't currently in "tiny" mode
        if not self.screen.has_class("tiny"):
            footer.display = self.footer_preferred_visible

        self.check_window_size()


if __name__ == "__main__":
    MyApp().run()
