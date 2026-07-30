from cfdlab.cad_backend.invoker import ReflectionInvoker


class A:

    class B:

        @staticmethod
        def hello(x):

            return x + 1


def test_resolve():

    invoker = ReflectionInvoker()

    target = invoker.resolve(
        A,
        "B.hello",
    )

    assert target(2) == 3


def test_invoke():

    invoker = ReflectionInvoker()

    value = invoker.invoke(
        A,
        "B.hello",
        5,
    )

    assert value == 6