from tkinter import messagebox
from models.game_logic import Game2048
from models.player_manager import PlayerManager
from views.login_screen import LoginScreen
from views.game_screen import GameScreen


class GameController:

    KEYS = {
        'w': 'up', 'up': 'up',
        'a': 'left', 'left': 'left',
        's': 'down', 'down': 'down',
        'd': 'right', 'right': 'right',
    }   # Cho cả phím WSAD và phím mũi tên

    def __init__(self, root):
        self.root = root
        self.player_manager = PlayerManager()

        self.current_screen = None
        self.current_username = None
        self.high_score = 0
        self.game = None

        # Đảm bảo đóng cửa sổ bằng nút X vẫn lưu tiến độ
        self.root.protocol("WM_DELETE_WINDOW", self.on_app_close)

        # Khởi động tại màn hình đăng nhập
        self.show_login_screen()

    def _clear_screen(self):
        if self.current_screen is not None:
            self.current_screen.destroy()
            self.current_screen = None

    def show_login_screen(self):
        self._clear_screen()
        self.root.unbind("<Key>")
        self.game = None
        self.current_username = None

        players = self.player_manager.get_all_usernames()
        self.current_screen = LoginScreen(self.root, existing_players=players, on_new_game=self.handle_new_game, on_resume_game=self.handle_resume_game)
        self.current_screen.pack(fill="both", expand=True)

    def handle_new_game(self, username, board_size):
        ok, msg = self.player_manager.create_player(username, board_size)
        if not ok:
            self.current_screen.show_error(msg)
            return
        self._enter_game(username.strip())

    def handle_resume_game(self, username):
        self._enter_game(username)

    def _enter_game(self, username):
        data = self.player_manager.load_game(username)
        if data is None:
            self.current_screen.show_error("Không tìm thấy dữ liệu tài khoản!")
            return

        self.current_username = data["username"]
        self.high_score = data.get("high_score", 0)
        board_size = data.get("board_size", 4)

        self.game = Game2048(board_size)
        if data.get("board"):
            # Nạp trạng thái Resume vào self.game
            self.game.board = data["board"]
            self.game.score = data.get("score", 0)
            self.game.undo_stack = data.get("undo_stack", [])[-Game2048.MAX_UNDO_STEPS:]
            self.game.redo_stack = data.get("redo_stack", [])
            self.game.target_score = data.get("target_score", 2048)
        else:
            # Tài khoản mới: lưu ngay bàn cờ vừa random 2 ô đầu
            self._save_current_state()

        self._clear_screen()
        self.current_screen = GameScreen(
            self.root,
            board_size=board_size,
            username=self.current_username,
            on_undo=self.handle_undo,
            on_redo=self.handle_redo,
            on_restart=self.handle_restart,
            on_exit=self.handle_exit,
        )
        self.current_screen.pack(fill="both", expand=True)
        self._refresh_game_ui()

        self.root.bind("<Key>", self.handle_key_press)
        self.root.focus_set()

    def _save_current_state(self):
        # Đóng gói trạng thái self.game gọi self.player_manager.save_game(...)
        if self.game is None or self.current_username is None:
            return

        state = {
            'board_size': self.game.size,
            'score': self.game.score,
            'high_score': max(self.high_score, self.game.score),
            'board': self.game.board,
            'undo_stack': self.game.undo_stack,
            'redo_stack': self.game.redo_stack,
            'target_score': self.game.target_score,
        }

        self.player_manager.save_game(self.current_username, state)

    def _refresh_game_ui(self):
        # Cập nhật self.high_score và gọi self.current_screen.update_ui(...)
        self.high_score = max(self.high_score, self.game.score)
        self.current_screen.update_ui(self.game.board, self.game.score, self.high_score)

    def handle_key_press(self, event):
        key = event.keysym.lower()
        if key not in self.KEYS:
            return
        
        moved = self.game.move(self.KEYS[key])

        if not moved:
            return

        self._refresh_game_ui()
        self._save_current_state()

        if self.game.has_won():
            milestone = self.game.target_score
            self.game.advance_target()
            self._save_current_state()
            messagebox.showinfo("Chiến thắng!", f"Chúc mừng bạn đã đạt mốc {milestone}!\nBạn có thể tiếp tục chơi để chinh phục mốc tiếp theo.")

        if self.game.is_game_over():
            play_again = messagebox.askyesno("Game Over", f"Hết nước đi rồi!\nĐiểm của bạn: {self.game.score}\nBạn có muốn chơi ván mới không?")

            if play_again:
                self._reset_game()

    def handle_undo(self):
        # Gọi self.game.undo() -> nếu thành công thì lưu và vẽ lại UI
        undo = self.game.undo()
        if undo:
            self._save_current_state()
            self._refresh_game_ui()

        self.root.focus_set()

    def handle_redo(self):
        redo = self.game.redo()
        if redo:
            self._save_current_state()
            self._refresh_game_ui()

        self.root.focus_set()

    def handle_restart(self):
        if self.game is None:
            return

        confirm = messagebox.askyesno("Chơi lại", "Bạn có chắc muốn chơi lại từ đầu không?\nĐiểm hiện tại và lịch sử Undo/Redo sẽ bị xóa.")
        if confirm:
            self._reset_game()

    def _reset_game(self):
        self.game = Game2048(self.game.size)
        self._save_current_state()
        self._refresh_game_ui()
        self.root.focus_set()

    def handle_exit(self):
        # Lưu trạng thái hiện tại và quay về màn hình đăng nhập
        self._save_current_state()
        self.show_login_screen()

    def on_app_close(self):
        # Nếu đang trong ván chơi (self.game is not None) thì lưu state rồi mới self.root.destroy()
        if self.game:
            self._save_current_state()

        self.root.destroy()