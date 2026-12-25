from pathlib import Path

BOMB_ICON_PATH = Path(__file__).resolve().parent.parent / "assets" / "icons" / "bomb.png"

TILE_COLORS = {
    0: ('#1E3773', '#1E3773'),
    2: ('#DCE2F2', '#001949'),
    4: ('#B4C0DF', '#001949'),
    8: ('#8D9AC5',	'#001949'),
    16: ('#6B7CC7', '#FFFFFF'),
    32: ('#5567C9', '#FFFFFF'),
    64: ('#3948A3', '#FFFFFF'),
    128: ('#FFC2B8', '#001949'),
    256: ('#F09EA3', '#001949'),
    512: ('#E17A8D', '#001949'),
    1024: ('#B84A69', '#FFFFFF'),
    2048: ('#001949', '#FFC2B8'),
}
DEFAULT_TILE_COLOR = ('#000E2B', '#FFC2B8')

UI_COLORS = {
    'bg_main' : '#001949',
    'bg_surface' : '#13295C',
    'btn_primary' : '#5567C9',
    'btn_primary_hover' : '#6B7CE0',
    'btn_secondary' : '#8D9AC5',
    'btn_secondary_hover' : '#A5B1D6',
    'btn_danger' : '#E17A8D',
    'btn_danger_hover' : '#EB91A2',
    'accent' : '#FFC2B8',
    'text_light' : '#F5F7FF',
    'text_muted' : '#8D9AC5',
    'text_dark' : '#001949'
}

def get_tile_colors(value):
    return TILE_COLORS.get(value, DEFAULT_TILE_COLOR)

def get_tile_font(value, board_size):
    base_size = int(136 / board_size)
    if value >= 1024:
        size = int(base_size * 0.7)
    elif value >= 128:
        size = int(base_size * 0.85)
    else:
        size = base_size
    return ("Arial", size, "bold")

def get_bomb_icon_size(board_size):
    tile_span = 420 / board_size
    return max(12, int(tile_span * 0.28))