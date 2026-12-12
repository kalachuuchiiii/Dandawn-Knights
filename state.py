
from entities import PlayerState, PreparationState
from typing import Literal

mode: Literal['menu', 'preparation', 'battle'] = 'menu'

player_1: PlayerState | None = None  
player_2: PlayerState | None = None
preparation_state: PreparationState | None = None


