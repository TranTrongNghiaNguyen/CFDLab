from unittest.mock import MagicMock
from unittest.mock import patch

from cfdlab.cad_backend.command import CADCommand
from cfdlab.cad_backend.nx.session import NXSession
from cfdlab.cad_backend.workflow import CADWorkflow


def test_execute_single_command():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    builder = MagicMock()

    work_part.Features.CreateBlockBuilder.return_value = builder

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        workflow = CADWorkflow()

        workflow.add(
            CADCommand(
                target="Features.CreateBlockBuilder",
            )
        )

        results = workflow.run(session)

        assert results == [
            builder,
        ]


def test_execute_multiple_commands():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    block = MagicMock()

    cylinder = MagicMock()

    work_part.Features.CreateBlockBuilder.return_value = block

    work_part.Features.CreateCylinderBuilder.return_value = cylinder

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        workflow = CADWorkflow()

        workflow.extend(
            [
                CADCommand(
                    target="Features.CreateBlockBuilder",
                ),
                CADCommand(
                    target="Features.CreateCylinderBuilder",
                ),
            ]
        )

        results = workflow.run(session)

        assert results == [
            block,
            cylinder,
        ]


def test_empty_workflow():

    workflow = CADWorkflow()

    session = MagicMock()

    assert workflow.run(session) == []

    session.execute.assert_not_called()


def test_extend():

    workflow = CADWorkflow()

    command1 = CADCommand(target="A")

    command2 = CADCommand(target="B")

    workflow.extend(
        [
            command1,
            command2,
        ]
    )

    assert workflow.commands == [
        command1,
        command2,
    ]