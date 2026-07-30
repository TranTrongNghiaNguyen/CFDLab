from unittest.mock import MagicMock
from unittest.mock import patch

from cfdlab.cad_backend.nx.session import NXSession


def test_connect():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        assert session.root is work_part


def test_disconnect():

    session = NXSession()

    session._nxopen = MagicMock()
    session._session = MagicMock()
    session._work_part = MagicMock()

    session.disconnect()

    assert session._nxopen is None
    assert session._session is None
    assert session._work_part is None