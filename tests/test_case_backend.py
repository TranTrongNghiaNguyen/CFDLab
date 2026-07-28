from cfdlab.case import CaseFactory


def test_case_default_backend():

    case = CaseFactory.create("Airfoil")

    assert case.backend == "su2"


def test_case_backend_can_be_changed():

    case = CaseFactory.create("Airfoil")

    case.backend = "openfoam"

    assert case.backend == "openfoam"