from unittest.mock import MagicMock
from unittest.mock import patch

from cfdlab.cad_backend.command import CADCommand
from cfdlab.cad_backend.nx.session import NXSession


def test_execute():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    builder = MagicMock()

    work_part.Features.CreateCylinderBuilder.return_value = builder

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        command = CADCommand(
            target="Features.CreateCylinderBuilder",
        )

        result = session.execute(
            command,
        )

        assert result is builder


def test_execute_nested_method():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    builder = MagicMock()

    work_part.Features.CreateExtrudeBuilder.return_value = builder

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        command = CADCommand(
            target="Features.CreateExtrudeBuilder",
            args=(None,),
        )

        result = session.execute(command)

        assert result is builder

        work_part.Features.CreateExtrudeBuilder.assert_called_once_with(
            None,
        )


def test_execute_keyword_arguments():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    feature = MagicMock()

    work_part.Features.CreateSomething.return_value = feature

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        command = CADCommand(
            target="Features.CreateSomething",
            kwargs={
                "commit": True,
            },
        )

        result = session.execute(command)

        assert result is feature

        work_part.Features.CreateSomething.assert_called_once_with(
            commit=True,
        )