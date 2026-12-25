import random
import copy

#Logic gộp trên 1 hàng (vuốt sang trái)
def merge_row_left(row):
    no_space = [x for x in row if x != 0]   #Loại bỏ các số 0 ở giữa

    new_row = []
    score = 0

    i = 0   #Bắt đầu gộp từ bên trái
    while i < len(no_space):
        if i < len(no_space) - 1 and no_space[i] == no_space[i + 1]:   #Gộp khi gặp số kề bằng nhau, khi đã bằng nhau phải nhảy cóc qua số vừa gộp
            new_row.append(no_space[i] * 2)
            i += 1
            score += new_row[-1]
        else:   #Không gộp được thì thêm vào hàng mới
            new_row.append(no_space[i])
        i += 1

    new_row += [0] * (len(row) - len(new_row))   #Thêm lại các số 0 vào cuối

    return new_row, score   #Trả về 1 tuple là hàng mới và số điểm được thêm vào


def reverse(board):
    return [row[::-1] for row in board]   #Đảo ngược từng hàng


def transpose(board):
    return [list(row) for row in zip(*board)]   #Hàm zip trả về ma trận chuyển vị bằng cách lấy cái phần tử cùng index tạo thành 1 list


def move_left(board):
    new_board = []
    total_score = 0
    moved = False

    for row in board:
        merged_row, row_score = merge_row_left(row)   #Gán giá trị hàng mới và điểm có được từ hàng đó
        new_board.append(list(merged_row))   #Thêm từng hàng mới
        total_score += row_score
        if list(merged_row) != row:   #Chuyển thành True khi và chỉ khi đã có sự thay đổi
            moved = True

    return new_board, total_score, moved


def move_right(board):
    reversed_board = reverse(board)

    new_board, total_score, moved = move_left(reversed_board)

    new_board = reverse(new_board)

    return new_board, total_score, moved


def move_up(board):
    transposed_board = transpose(board)

    new_board, total_score, moved = move_left(transposed_board)

    new_board = transpose(new_board)

    return new_board, total_score, moved


def move_down(board):
    transposed_board = transpose(board)
    reversed_board = reverse(transposed_board)

    new_board, total_score, moved = move_left(reversed_board)

    new_board = reverse(new_board)
    new_board = transpose(new_board)

    return new_board, total_score, moved


move_actions = {
    'left': move_left,
    'right': move_right,
    'up': move_up,
    'down': move_down
}


class Game2048:
    MAX_UNDO_STEPS = 50

    def __init__(self, size = 4):
        self.size = size
        self.score = 0
        self.board = [[0] * size for _ in range(size)]
        self.undo_stack = []
        self.redo_stack = []
        self.target_score = 2048

        self.spawn_tile()
        self.spawn_tile()


    def spawn_tile(self):
        board = self.board
        
        size = len(board)

        empty_cells = [(r, c) for r in range(size) for c in range(size) if board[r][c] == 0]

        if not empty_cells:
            return

        r, c = random.choice(empty_cells)
        board[r][c] = 2 if random.random() < 0.9 else 4

        return


    def _push_undo(self):
        self.undo_stack.append((copy.deepcopy(self.board), self.score))
        if len(self.undo_stack) > self.MAX_UNDO_STEPS:
            self.undo_stack = self.undo_stack[-self.MAX_UNDO_STEPS:]


    def move(self, direction):
        if direction not in move_actions:
            return False

        new_board, turn_score, moved = move_actions[direction](self.board)

        if moved:
            self._push_undo()
            self.redo_stack.clear()

            self.board = new_board
            self.score += turn_score

            self.spawn_tile()
            
        return moved


    def undo(self):
        if not self.undo_stack:
            return False
        
        self.redo_stack.append((copy.deepcopy(self.board), self.score))
        self.board, self.score = copy.deepcopy(self.undo_stack.pop())

        return True


    def redo(self):
        if not self.redo_stack:
            return False

        self._push_undo()
        self.board, self.score = copy.deepcopy(self.redo_stack.pop())

        return True


    def is_game_over(self):
        size = len(self.board)

        for r in range(size):
            for c in range(size):
                if self.board[r][c] == 0:
                    return False
                else:
                    if r != size - 1 and c != size - 1:
                        if self.board[r][c] == self.board[r + 1][c] or self.board[r][c] == self.board[r][c + 1]:
                            return False
                    elif r != size - 1 and c == size - 1:
                        if self.board[r][c] == self.board[r + 1][c]:
                            return False
                    elif r == size - 1 and c != size - 1:
                        if self.board[r][c] == self.board[r][c + 1]:
                            return False

        return True


    def has_won(self):
        return any(cell >= self.target_score for row in self.board for cell in row)

    def advance_target(self):
        self.target_score *= 2


if __name__ == "__main__":
    game = Game2048(size=4)
    key_map = {'w': 'up', 's': 'down', 'a': 'left', 'd': 'right'}

    while True:
        print("\n" + "-" * 20)
        print(f"Score: {game.score}")
        for row in game.board:
            print("\t".join(str(x) if x != 0 else "." for x in row))

        if game.is_game_over():
            print("GAME OVER!")
            break

        cmd = input("Nhập lệnh (w/s/a/d | u: undo | r: redo | q: thoát): ").strip().lower()
        if cmd == 'q':
            break
        elif cmd == 'u':
            game.undo()
        elif cmd == 'r':
            game.redo()
        elif cmd in key_map:
            game.move(key_map[cmd])