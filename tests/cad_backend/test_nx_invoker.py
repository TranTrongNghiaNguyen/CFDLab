from unittest.mock import MagicMock
from unittest.mock import patch

from cfdlab.cad_backend.nx.session import NXSession
from cfdlab.cad_backend.invoker import ReflectionInvoker


def test_invoke():

    session = NXSession()

    nxopen = MagicMock()

    nx_session = MagicMock()

    work_part = MagicMock()

    nx_session.Parts.Work = work_part

    nxopen.Session.GetSession.return_value = nx_session

    cylinder = MagicMock()

    work_part.Features.CreateCylinderBuilder.return_value = cylinder

    with patch(
        "cfdlab.cad_backend.nx.session.ModuleLoader.load",
        return_value=nxopen,
    ):

        session.connect()

        result = session.invoke(
            "Features.CreateCylinderBuilder",
        )

        assert result is cylinder


def test_resolve_property():

    invoker = ReflectionInvoker()

    root = MagicMock()

    bodies = MagicMock()

    root.Bodies = bodies

    result = invoker.resolve(
        root,
        "Bodies",
    )

    assert result is bodies