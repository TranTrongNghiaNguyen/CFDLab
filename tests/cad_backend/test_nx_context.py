from unittest.mock import MagicMock
from unittest.mock import patch

from cfdlab.cad_backend.nx.session import NXSession


def test_context():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    undo = MagicMock()

    undo.__enter__.return_value = undo

    undo.__exit__.return_value = None

    work_part.UndoMark.return_value = undo

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        with session.context("UndoMark"):

            pass

        work_part.UndoMark.assert_called_once()