from tkinter import TclError
import customtkinter as ctk

try:
    from PIL import Image
except ImportError:
    Image = None

from views.components import (
    BOMB_ICON_PATH,
    UI_COLORS,
    get_bomb_icon_size,
    get_tile_colors,
    get_tile_font,
)


class GameScreen(ctk.CTkFrame):
    STAGE_DELAY_MS = 300

    def __init__(
        self,
        master,
        board_size=4,
        username="Player",
        game_mode="classic",
        on_undo=None,
        on_redo=None,
        on_restart=None,
        on_exit=None,
    ):
        super().__init__(master, fg_color=UI_COLORS["bg_main"])
        self.board_size = board_size
        self.game_mode = game_mode
        self.cells = []
        self.board_frame = None
        self.bomb_icon = None
        self.bomb_header_icon = None
        self.bomb_badge = None
        self.bomb_status_frame = None
        self.bomb_countdown_label = None
        self._anim_after_ids = []

        if self.game_mode == "moving_bomb":
            self._load_bomb_images()

        # Dựng 3 tầng giao diện từ trên xuống dưới
        self._create_header(username)
        self._create_board()
        self._create_controls(on_undo, on_redo, on_restart, on_exit)

    def _load_bomb_images(self):
        if Image is None:
            return
        board_icon_size = get_bomb_icon_size(self.board_size)
        header_icon_size = 24
        try:
            with Image.open(BOMB_ICON_PATH) as raw_img:
                pil_img = raw_img.convert("RGBA")
            self.bomb_icon = ctk.CTkImage(
                light_image=pil_img,
                dark_image=pil_img,
                size=(board_icon_size, board_icon_size),
            )
            self.bomb_header_icon = ctk.CTkImage(
                light_image=pil_img,
                dark_image=pil_img,
                size=(header_icon_size, header_icon_size),
            )
        except (OSError, ValueError):
            self.bomb_icon = None
            self.bomb_header_icon = None

    def _format_username(self, username, max_len=10):
        if self.game_mode == "moving_bomb" and len(username) > max_len:
            return username[:max_len - 3] + "..."
        return username

    def _create_header(self, username):
        #Dựng thanh trên cùng: tiêu đề, tên người chơi, self.score_label và self.best_label
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=40, pady=(20, 12))

        left_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        left_frame.pack(side="left")

        ctk.CTkLabel(left_frame, text="2048", font=("Arial", 40, "bold"), text_color=UI_COLORS["accent"]).pack(anchor="w")

        ctk.CTkLabel(left_frame, text=self._format_username(username), font=("Arial", 20, 'bold'), text_color=UI_COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))

        best_box = ctk.CTkFrame(header_frame, fg_color=UI_COLORS["bg_surface"], corner_radius=8)
        best_box.pack(side="right")

        ctk.CTkLabel(best_box, text="BEST", font=("Arial", 11, "bold"), text_color=UI_COLORS["accent"]).pack(padx=16, pady=(6, 0))

        self.best_label = ctk.CTkLabel(best_box, text="0", font=("Arial", 20, "bold"), text_color=UI_COLORS["text_light"])
        self.best_label.pack(padx=16, pady=(0, 6))

        score_box = ctk.CTkFrame(header_frame, fg_color=UI_COLORS["bg_surface"], corner_radius=8)
        score_box.pack(side="right", padx=(0, 10))

        ctk.CTkLabel(score_box, text="SCORE", font=("Arial", 11, "bold"), text_color=UI_COLORS["text_muted"]).pack(padx=16, pady=(6, 0))

        self.score_label = ctk.CTkLabel(score_box, text="0", font=("Arial", 20, "bold"), text_color=UI_COLORS["text_light"])
        self.score_label.pack(padx=16, pady=(0, 6))

        if self.game_mode == "moving_bomb":
            self.bomb_status_frame = ctk.CTkFrame(
                header_frame,
                fg_color=UI_COLORS["bg_surface"],
                corner_radius=10,
            )
            if self.bomb_header_icon is not None:
                ctk.CTkLabel(
                    self.bomb_status_frame,
                    text="",
                    image=self.bomb_header_icon,
                    fg_color="transparent",
                    width=24,
                    height=24,
                ).pack(side="left", padx=(10, 4), pady=6)
            else:
                ctk.CTkLabel(
                    self.bomb_status_frame,
                    text="💣",
                    font=("Arial", 16),
                    text_color=UI_COLORS["accent"],
                ).pack(side="left", padx=(10, 4), pady=6)

            self.bomb_countdown_label = ctk.CTkLabel(
                self.bomb_status_frame,
                text="7",
                font=("Arial", 20, "bold"),
                text_color=UI_COLORS["text_light"],
                width=22,
            )
            self.bomb_countdown_label.pack(side="left", padx=(0, 10), pady=6)
            self.bomb_status_frame.place(in_=header_frame, relx=0.41, rely=0.5, anchor="center")


    def _create_board(self):
        # Đưa chính đoạn code lưới ở bước đệm 2 vào đây:
        # - Khung cha là self (thay vì app)
        # - Kích thước lấy từ self.board_size (thay vì số cứng 4)
        # - Text ban đầu là "", lưu mảng 2 chiều vào self.cells
        self.board_frame = ctk.CTkFrame(self, fg_color=UI_COLORS["bg_surface"], width=420, height=420, corner_radius=12)
        self.board_frame.pack(pady=8)
        self.board_frame.grid_propagate(False)

        size = self.board_size

        for i in range(size):
            self.board_frame.grid_rowconfigure(i, weight=1, uniform="tile")
            self.board_frame.grid_columnconfigure(i, weight=1, uniform="tile")

        empty_bg, empty_text = get_tile_colors(0)

        for r in range(size):
            row_cells = []

            for c in range(size):
                cell = ctk.CTkLabel(self.board_frame, text='', fg_color=empty_bg, text_color=empty_text, corner_radius=8)
                cell.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
                row_cells.append(cell)

            self.cells.append(row_cells)

        if self.game_mode == "moving_bomb":
            badge_size = get_bomb_icon_size(self.board_size)
            if self.bomb_icon is not None:
                self.bomb_badge = ctk.CTkLabel(
                    self.board_frame,
                    text="",
                    image=self.bomb_icon,
                    fg_color=empty_bg,
                    width=badge_size,
                    height=badge_size,
                    corner_radius=0,
                )
            else:
                badge_font_size = max(8, int(badge_size * 0.7))
                self.bomb_badge = ctk.CTkLabel(
                    self.board_frame,
                    text="💣",
                    font=("Arial", badge_font_size, "bold"),
                    text_color=UI_COLORS["btn_danger"],
                    fg_color=empty_bg,
                    width=badge_size,
                    height=badge_size,
                    corner_radius=0,
                )

    def _create_controls(self, on_undo, on_redo, on_restart, on_exit):
        #Tạo 1 CTkFrame trong suốt ở dưới bàn cờ

        controls_frame = ctk.CTkFrame(self, fg_color='transparent')
        controls_frame.pack(pady=(16, 20))

        #Xếp ngang (side="left") 4 nút CTkButton: Undo, Redo, Chơi lại, Exit
        #Gắn command=on_undo, command=on_redo, command=on_restart, command=on_exit

        undo_button = ctk.CTkButton(controls_frame, fg_color=UI_COLORS["btn_secondary"], hover_color=UI_COLORS["btn_secondary_hover"], text='UNDO', text_color=UI_COLORS["text_dark"], font=("Arial", 14, "bold"), corner_radius=8, width=98, height=38, command=on_undo)
        undo_button.pack(side='left', padx = 5)

        redo_button = ctk.CTkButton(controls_frame, fg_color=UI_COLORS["btn_secondary"], hover_color=UI_COLORS["btn_secondary_hover"], text='REDO', text_color=UI_COLORS["text_dark"], font=("Arial", 14, "bold"), corner_radius=8, width=98, height=38, command=on_redo)
        redo_button.pack(side='left', padx = 5)

        restart_button = ctk.CTkButton(controls_frame, fg_color=UI_COLORS["btn_primary"], hover_color=UI_COLORS["btn_primary_hover"], text='RESTART', text_color=UI_COLORS["text_light"], font=("Arial", 14, "bold"), corner_radius=8, width=98, height=38, command=on_restart)
        restart_button.pack(side='left', padx = 5)

        exit_button = ctk.CTkButton(controls_frame, fg_color=UI_COLORS["btn_danger"], hover_color=UI_COLORS["btn_danger_hover"], text='EXIT', text_color=UI_COLORS["text_dark"], font=("Arial", 14, "bold"), corner_radius=8, width=98, height=38, command=on_exit)
        exit_button.pack(side='left', padx = 5)

    def update_ui(
        self,
        board,
        score,
        high_score,
        bomb_pos=None,
        bomb_countdown=None,
        exploded_pos=None,
    ):
        # 1. Cập nhật self.score_label và self.best_label bằng .configure(text=str(...))

        self.score_label.configure(text=str(score))
        self.best_label.configure(text=str(high_score))

        # 2. Duyệt 2 vòng for r, c trong range(self.board_size):
        for r in range(self.board_size):
            for c in range(self.board_size):

                val = board[r][c]
                if exploded_pos == (r, c):
                    bg_color = UI_COLORS["btn_danger"]
                    text_color = UI_COLORS["text_dark"]
                    display_text = ""
                else:
                    bg_color, text_color = get_tile_colors(val)
                    display_text = '' if val == 0 else str(val)
                self.cells[r][c].configure(text=display_text, fg_color=bg_color, text_color=text_color, font = get_tile_font(val, self.board_size))

        # 3. Cập nhật huy hiệu bom đồng bộ màu nền với ô đang đứng
        if self.bomb_badge is not None:
            if bomb_pos is not None:
                br, bc = bomb_pos
                tile_bg = (
                    UI_COLORS["btn_danger"]
                    if exploded_pos == (br, bc)
                    else get_tile_colors(board[br][bc])[0]
                )
                if self.board_size >= 8:
                    relx, rely = 0.76, 0.24
                else:
                    relx, rely = 0.82, 0.18
                self.bomb_badge.configure(fg_color=tile_bg)
                self.bomb_badge.place(
                    in_=self.cells[br][bc],
                    relx=relx,
                    rely=rely,
                    anchor="center",
                )
                self.bomb_badge.lift()
            else:
                self.bomb_badge.place_forget()

        # 4. Cập nhật nhãn đếm ngược bom trên Header
        if self.bomb_countdown_label is not None and bomb_countdown is not None:
            countdown_color = (
                UI_COLORS["btn_danger"]
                if bomb_countdown <= 1
                else UI_COLORS["text_light"]
            )
            self.bomb_countdown_label.configure(
                text=str(bomb_countdown),
                text_color=countdown_color,
            )

    def play_explosion_sequence(self, stages, high_score, delay_ms=STAGE_DELAY_MS, on_complete=None):
        self.cancel_animations()
        if not stages:
            if on_complete:
                on_complete()
            return

        def _show_stage(index):
            if not self.winfo_exists():
                return
            board, score, bomb_pos, bomb_countdown, exploded_pos = stages[index]
            self.update_ui(
                board,
                score,
                high_score,
                bomb_pos=bomb_pos,
                bomb_countdown=bomb_countdown,
                exploded_pos=exploded_pos,
            )
            if index + 1 < len(stages):
                after_id = self.after(delay_ms, lambda: _show_stage(index + 1))
                self._anim_after_ids.append(after_id)
            else:
                self._anim_after_ids.clear()
                if on_complete:
                    on_complete()

        _show_stage(0)

    def cancel_animations(self):
        for after_id in self._anim_after_ids:
            try:
                self.after_cancel(after_id)
            except (TclError, ValueError):
                pass
        self._anim_after_ids.clear()

    def destroy(self):
        self.cancel_animations()
        super().destroy()