from utils.ui import interface
from utils.worksheet_ui import worksheet_shortcut


def momentum():
    from utils.generators.momentum_generators.momentum import MomentumGenerator
    title = "Momentum"
    prefix = "momentum"
    difficulties = ["Easy"]
    generator = MomentumGenerator()
    worksheet_shortcut(title)
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(setup_workspace=True)

def impulse():
    from utils.generators.momentum_generators.impulse_generator import ImpulseGenerator
    title = "Impulse"
    prefix = "impulse"
    difficulties = ["Easy","Medium","Hard"]
    generator = ImpulseGenerator()
    worksheet_shortcut(title)
    metadata = generator.stored_metadata()
    
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(diagram_title="Diagram", expanded=True)


def collisions():
    from utils.generators.momentum_generators.collision_generator import CollisionGenerator
    title = "Collisions"
    prefix = "collisions"
    difficulties = ["Easy"]
    generator = CollisionGenerator()
    worksheet_shortcut(title)
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout()


