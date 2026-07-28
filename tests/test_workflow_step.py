from cfdlab.application.workflow import WorkflowStep


def test_create_workflow_step():

    step = WorkflowStep(
        name="mesh",
        task="generate_mesh",
        provider="gmsh",
        parameters={
            "size": 0.01,
        },
        metadata={
            "order": 1,
        },
    )

    assert step.name == "mesh"
    assert step.task == "generate_mesh"
    assert step.provider == "gmsh"
    assert step.parameters["size"] == 0.01
    assert step.metadata["order"] == 1


def test_default_values():

    step = WorkflowStep(
        name="solve",
    )

    assert step.task is None
    assert step.provider is None
    assert step.parameters == {}
    assert step.metadata == {}