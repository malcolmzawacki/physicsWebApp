"""Reading options and blank organizing fields for matching motion graphs."""


_GRAPH_TYPES = {
    "Position-Time First": ("position–time", "velocity–time"),
    "Velocity-Time First": ("velocity–time", "position–time"),
}


def organizer_groups(problem):
    """Use the given graph's axes to choose prompts for the student's notes."""
    kind = problem.get("problem_type")
    if kind == "Position-Time First":
        fields = ["Slope of given graph", "Direction of motion", "How speed changes"]
    elif kind == "Velocity-Time First":
        fields = ["Sign of velocity", "How speed changes", "Slope of matching graph"]
    else:
        return []
    return [("Compare the motion in the graphs", fields)]


def prepare_section(section, kind):
    """Keep the graph choices and answers while adding optional reading supports."""
    source, target = _GRAPH_TYPES[kind]
    section["section_instructions"] = (
        f"Match each {source} graph to the {target} graph A, B, or C."
    )
    section["simple_instructions"] = (
        f"Look at the {source} graph. Which {target} graph shows the same motion?"
    )
    section["emphasis_terms"] = [f"{source} graph", f"{target} graph", "same motion", "A, B, or C"]
    for problem in section["problems"]:
        problem["question"] = "Answer: ______"
        problem["worksheet_organizer"] = organizer_groups({"problem_type": kind})
