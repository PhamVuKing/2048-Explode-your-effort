import customtkinter as ctk
from controllers.game_controller import GameController


def main():
    app = ctk.CTk()
    app.title("Game 2048")
    app.geometry("500x660")
    app.resizable(False, False)

    GameController(app)
    app.mainloop()


if __name__ == "__main__":
    main()