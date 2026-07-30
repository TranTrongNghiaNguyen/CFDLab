# tests/cad_backend/test_session.py

from cfdlab.cad_backend.session import CADSession
from unittest.mock import MagicMock

class DummyContext:

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        return None


class Dummy:

    Context = DummyContext

    class Math:

        @staticmethod
        def add(a, b):
            return a + b


class DummySession(CADSession):

    def connect(self):
        pass

    def disconnect(self):
        pass

    @property
    def root(self):
        return Dummy


def test_session_invoke():

    session = DummySession()

    value = session.invoke(
        "Math.add",
        2,
        3,
    )

    assert value == 5


def test_session_context():

    session = DummySession()

    with session.context("Context") as ctx:

        assert isinstance(
            ctx,
            DummyContext,
        )


def test_resolve():

    session = MagicMock(spec=CADSession)

    invoker = MagicMock()

    root = MagicMock()

    expected = MagicMock()

    invoker.resolve.return_value = expected

    session._invoker = invoker
    session.root = root

    result = CADSession.resolve(
        session,
        "Features",
    )

    assert result is expected

    invoker.resolve.assert_called_once_with(
        root,
        "Features",
    )