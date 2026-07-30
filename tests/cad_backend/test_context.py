from cfdlab.cad_backend.context import CADContext


class DummyContext:

    def __init__(self):
        self.entered = False

    def __enter__(self):
        self.entered = True
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        self.entered = False


def test_context():

    dummy = DummyContext()

    wrapper = CADContext(dummy)

    with wrapper as ctx:

        assert ctx.entered

    assert not dummy.entered