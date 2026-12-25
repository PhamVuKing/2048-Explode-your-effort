import customtkinter as ctk
from views.components import UI_COLORS, get_tile_colors, get_tile_font


class GameScreen(ctk.CTkFrame):
    def __init__(
        self,
        master,
        board_size=4,
        username="Player",
        on_undo=None,
        on_redo=None,
        on_restart=None,
        on_exit=None,
    ):
        super().__init__(master, fg_color=UI_COLORS["bg_main"])
        self.board_size = board_size
        self.cells = []

        # Dựng 3 tầng giao diện từ trên xuống dưới
        self._create_header(username)
        self._create_board()
        self._create_controls(on_undo, on_redo, on_restart, on_exit)

    def _create_header(self, username):
        #Dựng thanh trên cùng: tiêu đề, tên người chơi, self.score_label và self.best_label
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=40, pady=(20, 12))

        left_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        left_frame.pack(side="left")

        ctk.CTkLabel(left_frame, text="2048", font=("Arial", 40, "bold"), text_color=UI_COLORS["accent"]).pack(anchor="w")

        ctk.CTkLabel(left_frame, text=username, font=("Arial", 20, 'bold'), text_color=UI_COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))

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


    def _create_board(self):
        # Đưa chính đoạn code lưới ở bước đệm 2 vào đây:
        # - Khung cha là self (thay vì app)
        # - Kích thước lấy từ self.board_size (thay vì số cứng 4)
        # - Text ban đầu là "", lưu mảng 2 chiều vào self.cells
        board_frame = ctk.CTkFrame(self, fg_color=UI_COLORS["bg_surface"], width=420, height=420, corner_radius=12)
        board_frame.pack(pady=8)
        board_frame.grid_propagate(False)

        size = self.board_size

        for i in range(size):
            board_frame.grid_rowconfigure(i, weight=1, uniform="tile")
            board_frame.grid_columnconfigure(i, weight=1, uniform="tile")

        empty_bg, empty_text = get_tile_colors(0)

        for r in range(size):
            row_cells = []

            for c in range(size):
                cell = ctk.CTkLabel(board_frame, text='', fg_color=empty_bg, text_color=empty_text, corner_radius=8)
                cell.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
                row_cells.append(cell)

            self.cells.append(row_cells)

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

    def update_ui(self, board, score, high_score):
        # 1. Cập nhật self.score_label và self.best_label bằng .configure(text=str(...))

        self.score_label.configure(text=str(score))
        self.best_label.configure(text=str(high_score))

        # 2. Duyệt 2 vòng for r, c trong range(self.board_size):
        for r in range(self.board_size):
            for c in range(self.board_size):

                val = board[r][c]
                bg_color, text_color = get_tile_colors(val)
                display_text = '' if val == 0 else str(val)
                self.cells[r][c].configure(text=display_text, fg_color=bg_color, text_color=text_color, font = get_tile_font(val, self.board_size))