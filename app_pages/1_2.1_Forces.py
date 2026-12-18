from utils.ui import interface
from utils.worksheet_ui import worksheet_shortcut

def newtons_2nd():
    worksheet_shortcut("Newton's Second Law")
    from utils.generators.force_generator import ForceGenerator
    title = "Newton's Second Law"
    prefix = "newtons_2nd"
    difficulties = ["Easy","Medium","Hard"]
    generator = ForceGenerator()
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(setup_workspace=True, primary_submit=True)


def tension():
    from utils.tension_support import organizer_groups
    worksheet_shortcut('Tension')
    from utils.generators.forces.tension_generator import TensionGenerator
    title = "Tension Problems"
    prefix = "tension"
    difficulties = ["Easy","Medium","Hard"]
    generator = TensionGenerator()
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(planner=organizer_groups)

def atwood():
    from utils.atwood_support import organizer_groups
    worksheet_shortcut('Atwood Machines')
    from utils.generators.forces.atwood_generator import AtwoodGenerator
    title = "Atwood Machines"
    prefix = "atwood"
    difficulties = ["Medium"]
    generator = AtwoodGenerator()
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(planner=organizer_groups)


def inclines():
    from utils.incline_support import organizer_groups
    worksheet_shortcut('Inclined Planes')
    from utils.generators.forces.incline_generator import InclineGenerator
    title = "Inclined Planes"
    prefix = "incline"
    difficulties = ["Medium"]
    generator = InclineGenerator()
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(planner=organizer_groups)

def centripetal_force():
    from utils.centripetal_support import organizer_groups
    worksheet_shortcut("Centripetal Force")
    from utils.generators.forces.centripetal_force_generator import CentripetalForceGenerator

    generator = CentripetalForceGenerator()
    ui = interface("centripetal_force", "Centripetal Force", generator,
                   generator.stored_metadata(), [generator.FIXED_DIFFICULTY])
    ui.unified_smart_layout(side_by_side=True, diagram_title="Geometry sketch", expanded=True,
                            planner=organizer_groups)


def center_of_mass():
    from utils.center_mass_support import organizer_groups
    worksheet_shortcut('Center of Mass')
    from utils.generators.forces.center_of_mass_generator import CenterOfMassGenerator
    title = "Center of Mass"
    prefix = "com"
    difficulties = ["Easy", "Medium", "Hard"]
    generator = CenterOfMassGenerator()
    metadata = generator.stored_metadata()
    ui = interface(prefix, title, generator, metadata, difficulties)
    ui.unified_smart_layout(planner=organizer_groups)

