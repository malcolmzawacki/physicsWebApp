"""Use the same blank planning fields on Momentum practice boards and paper."""
from utils import (
    collision_comparison_support, force_area_support, impulse_table_support,
    ledger_support, momentum_comparison_support,
)


BOARD_SUPPORT = {
    "Momentum Comparisons": momentum_comparison_support,
    "Collision Comparisons": collision_comparison_support,
    "Impulse and Momentum Change Table": impulse_table_support,
    "Hit and Stick Momentum Ledger": ledger_support,
    "Impulse from Force-Time Graphs": force_area_support,
}
