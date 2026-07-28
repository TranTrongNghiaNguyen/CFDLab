from cfdlab.application.execution.subprocess_task import SubprocessTask


def test_subprocess_task_name() -> None:
    task = SubprocessTask(
        [
            "python",
            "-V",
        ]
    )

    assert task.name == "python"


def test_subprocess_task_validate() -> None:
    task = SubprocessTask(
        [
            "python",
            "-V",
        ]
    )

    task.validate()