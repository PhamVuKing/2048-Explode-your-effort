import customtkinter as ctk
from views.components import UI_COLORS


class LoginScreen(ctk.CTkFrame):
    MODE_MAP = {
        'Classic': 'classic',
        'Moving Bomb': 'moving_bomb',
    }

    def __init__(
        self,
        master,
        existing_players=None,
        on_new_game=None,
        on_resume_game=None,
    ):
        super().__init__(master, fg_color=UI_COLORS['bg_main'])

        self.existing_players = existing_players or []
        self.on_new_game = on_new_game
        self.on_resume_game = on_resume_game

        # Dựng các khu vực từ trên xuống dưới
        self._create_title()
        self._create_new_game_card()
        self._create_resume_card()
        self._create_error_label()

    def _create_title(self):
        # Tiêu đề '2048' cỡ lớn (màu accent) + mô tả nhỏ màu text_muted
        ctk.CTkLabel(self, text='2048', text_color=UI_COLORS['accent'], font=('Arial', 54, 'bold')).pack(pady=(18, 0))
        ctk.CTkLabel(self, text='Boom boom boom', text_color=UI_COLORS['text_muted'], font=('Arial', 18)).pack(pady=(2, 10))

    def _create_new_game_card(self):
        # Thẻ tạo tài khoản mới
        new_game_card = ctk.CTkFrame(self, fg_color=UI_COLORS['bg_surface'], corner_radius=12)
        new_game_card.pack(fill='x', padx=40, pady=8)

        # Nhãn 'TẠO TÀI KHOẢN MỚI' và ô điền tên tài khoản
        ctk.CTkLabel(new_game_card, text='TẠO TÀI KHOẢN MỚI', text_color=UI_COLORS['text_light'], font=('Arial', 13, 'bold')).pack(anchor='w', padx=20, pady=(12, 8))
        self.username_entry = ctk.CTkEntry(new_game_card, placeholder_text='Nhập tên người chơi...', height=36, font=('Arial', 14), corner_radius=8, fg_color=UI_COLORS['bg_main'], border_color=UI_COLORS['btn_secondary'], border_width=1, text_color=UI_COLORS['text_light'], placeholder_text_color=UI_COLORS['text_muted'])
        self.username_entry.pack(fill='x', padx=20, pady=(0, 8))

        # Nhãn 'Kích thước bàn cờ' và ô điền kích thước
        ctk.CTkLabel(new_game_card, text='Kích thước bàn cờ (4-10):', font=('Arial', 13, 'bold'), text_color=UI_COLORS['text_muted']).pack(anchor='w', padx=20, pady=(0, 4))
        self.size_entry = ctk.CTkEntry(new_game_card, placeholder_text='Nhập số từ 4 - 10', height=36, font=('Arial', 14), corner_radius=8, fg_color=UI_COLORS['bg_main'], border_color=UI_COLORS['btn_secondary'], border_width=1, text_color=UI_COLORS['text_light'], placeholder_text_color=UI_COLORS['text_muted'])
        self.size_entry.pack(fill='x', padx=20, pady=(0, 8))
        self.size_entry.insert(0, '4')   #Mặc định là 4, người chơi có thể xóa

        # Bộ chọn chế độ chơi (Classic / Moving Bomb)
        ctk.CTkLabel(new_game_card, text='Chế độ chơi:', font=('Arial', 13, 'bold'), text_color=UI_COLORS['text_muted']).pack(anchor='w', padx=20, pady=(0, 4))
        self.mode_selector = ctk.CTkSegmentedButton(
            new_game_card,
            values=['Classic', 'Moving Bomb'],
            height=34,
            font=('Arial', 13, 'bold'),
            corner_radius=8,
            fg_color=UI_COLORS['bg_main'],
            selected_color=UI_COLORS['btn_primary'],
            selected_hover_color=UI_COLORS['btn_primary_hover'],
            unselected_color=UI_COLORS['bg_main'],
            unselected_hover_color=UI_COLORS['bg_surface'],
            text_color=UI_COLORS['text_light'],
        )
        self.mode_selector.set('Classic')
        self.mode_selector.pack(fill='x', padx=20, pady=(0, 12))

        # Nút 'BẮT ĐẦU CHƠI MỚI'
        ctk.CTkButton(new_game_card, text='BẮT ĐẦU CHƠI MỚI', fg_color=UI_COLORS['btn_primary'], hover_color=UI_COLORS['btn_primary_hover'], text_color=UI_COLORS['text_light'], height=38, font=('Arial', 14, 'bold'), corner_radius=8, command=self._handle_new_game).pack(fill='x', padx=20, pady=(0, 14))


    def _create_resume_card(self):
        resume_card = ctk.CTkFrame(self, fg_color=UI_COLORS['bg_surface'], corner_radius=12)
        resume_card.pack(fill='x', padx=40, pady=8)

        ctk.CTkLabel(resume_card, text='CHƠI TIẾP', font=('Arial', 13, 'bold'), text_color=UI_COLORS['text_light']).pack(anchor='w', padx=20, pady=(12, 8))

        has_players = len(self.existing_players) > 0

        self.player_combobox = ctk.CTkComboBox(resume_card, values=self.existing_players if has_players else ['Chưa có tài khoản'], height=36, font=('Arial', 14), corner_radius=8, border_color=UI_COLORS['btn_secondary'], border_width=1, button_color=UI_COLORS['btn_primary'], button_hover_color=UI_COLORS['btn_primary_hover'], dropdown_fg_color=UI_COLORS['bg_surface'], dropdown_hover_color=UI_COLORS['btn_primary'], dropdown_text_color=UI_COLORS['text_light'], fg_color=UI_COLORS['bg_main'], text_color=UI_COLORS['text_light'] if has_players else UI_COLORS['text_muted'])
        self.player_combobox.set(self.existing_players[0] if has_players else 'Chưa có tài khoản')
        self.player_combobox.configure(state='readonly' if has_players else 'disabled')
        self.player_combobox.pack(fill='x', padx=20, pady=(0, 10))

        self.resume_btn = ctk.CTkButton(resume_card, text='TIẾP TỤC', height=38, font=('Arial', 14, 'bold'), corner_radius=8, fg_color=UI_COLORS['btn_secondary'] if has_players else UI_COLORS['bg_main'], hover_color=UI_COLORS['btn_secondary_hover'], text_color=UI_COLORS['text_dark'] if has_players else UI_COLORS['text_muted'], state='normal' if has_players else 'disabled', command=self._handle_resume)
        self.resume_btn.pack(fill='x', padx=20, pady=(0, 14))


    def _create_error_label(self):
        self.error_label = ctk.CTkLabel(self, text='', text_color=UI_COLORS['btn_danger'], font=('Arial', 13, 'bold'))
        self.error_label.pack(pady=(6, 0))


    def _handle_new_game(self):
        self.show_error('')
        username = self.username_entry.get().strip()
        size_str = self.size_entry.get().strip()

        try:
            board_size = int(size_str)
        except ValueError:
            self.show_error('Kích thước bàn cờ phải là số nguyên!')
            return

        if not (4 <= board_size <= 10):
            self.show_error('Kích thước bàn cờ chỉ được từ 4 đến 10!')
            return

        game_mode = self.MODE_MAP.get(self.mode_selector.get(), 'classic')

        if self.on_new_game:
            self.on_new_game(username, board_size, game_mode)

    def _handle_resume(self):
        self.show_error('')
        if not self.existing_players:
            return

        username = self.player_combobox.get()
        if self.on_resume_game:
            self.on_resume_game(username)

    def show_error(self, message):
        self.error_label.configure(text=message)