import arcade

class SceneManager:
    def __init__(self, window: arcade.Window) -> None:
        self.window = window

    def show(self, view: arcade.View) -> None:
        self.window.show_view(view)
