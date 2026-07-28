from cfdlab.workflow import WorkflowStep


def test_create_step():

    step = WorkflowStep("mesh")

    assert step.name == "mesh"
    assert step.parameters == {}


def test_get_parameter():

    step = WorkflowStep(
        "mesh",
        {
            "size": 0.01,
        },
    )

    assert step.get("size") == 0.01


def test_get_default():

    step = WorkflowStep("mesh")

    assert step.get("missing", 123) == 123


def test_has_parameter():

    step = WorkflowStep(
        "mesh",
        {
            "size": 0.01,
        },
    )

    assert step.has("size")
    assert not step.has("solver")