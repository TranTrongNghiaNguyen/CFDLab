from cfdlab.project.factory import ProjectFactory

def test_add_case():

    project = ProjectFactory.create("Wing")

    project.add_case("case-1")

    assert project.case_ids == ["case-1"]


def test_add_case_is_unique():

    project = ProjectFactory.create("Wing")

    project.add_case("case-1")
    project.add_case("case-1")

    assert project.case_ids == ["case-1"]


def test_remove_case():

    project = ProjectFactory.create("Wing")

    project.add_case("case-1")

    project.remove_case("case-1")

    assert project.case_ids == []


def test_set_solver():

    project = ProjectFactory.create("Wing")

    project.set_solver("solver-1")

    assert project.solver_id == "solver-1"


def test_set_results():

    project = ProjectFactory.create("Wing")

    project.set_results("results-1")

    assert project.results_id == "results-1"