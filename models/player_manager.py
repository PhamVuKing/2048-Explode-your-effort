import copy

from utils.file_handler import save_encrypted_json, load_encrypted_json


class PlayerManager:
    def __init__(self, filepath='data/players.enc'):
        self.filepath = filepath
        self.players = load_encrypted_json(self.filepath, {})


    def get_all_usernames(self):
        return [info['username'] for info in self.players.values()]


    def player_exists(self, username):
        return username.strip().lower() in self.players


    def create_player(self, username, board_size = 4, game_mode='classic'):
        display_name = username.strip()
        cleaned_username = username.strip().lower()

        if not cleaned_username:
            return False, 'Tên người chơi không được để trống'

        elif self.player_exists(username):
            return False, 'Tên người chơi đã tồn tại'

        valid_mode = game_mode if game_mode in ('classic', 'moving_bomb') else 'classic'

        self.players[cleaned_username] = {
            'username': display_name,
            'board_size': board_size,
            'game_mode': valid_mode,
            'score': 0,
            'high_score': 0,
            'board': [],
            'undo_stack': [],
            'redo_stack': [],
            'bomb_pos': None,
            'bomb_countdown': None,
        }
        
        save_encrypted_json(self.filepath, self.players)
        return True, 'Tạo tài khoản thành công'


    def save_game(self, username, data):
        cleaned_username = username.strip().lower()

        if cleaned_username not in self.players:
            return False

        record = self.players[cleaned_username]   #Tạo view mới vẫn trỏ vào vị trí cleaned_username trên players

        current_high_score = record.get('high_score', 0)
        new_data = copy.deepcopy(data)
        record.update(new_data)

        record['high_score'] = max(current_high_score, record.get('high_score', 0), new_data.get('score', 0))

        save_encrypted_json(self.filepath, self.players)

        return True


    def load_game(self, username):
        cleaned_username = username.strip().lower()

        if cleaned_username not in self.players:
            return None
        
        return copy.deepcopy(self.players[cleaned_username])