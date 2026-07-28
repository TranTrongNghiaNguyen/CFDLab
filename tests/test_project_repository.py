from cfdlab.project.factory import ProjectFactory
from cfdlab.project.repository import ProjectRepository


def test_add_project():
    repo = ProjectRepository()

    project = ProjectFactory.create("Wing")

    repo.add(project)

    assert repo.exists(project.id)


def test_get_project():
    repo = ProjectRepository()

    project = ProjectFactory.create("Wing")

    repo.add(project)

    assert repo.get(project.id) == project


def test_list_projects():
    repo = ProjectRepository()

    p1 = ProjectFactory.create("Wing")
    p2 = ProjectFactory.create("Car")

    repo.add(p1)
    repo.add(p2)

    assert len(repo.get_all()) == 2


def test_remove_project():
    repo = ProjectRepository()

    project = ProjectFactory.create("Wing")

    repo.add(project)

    repo.remove(project.id)

    assert not repo.exists(project.id)


def test_clear_projects():
    repo = ProjectRepository()

    repo.add(ProjectFactory.create("Wing"))
    repo.add(ProjectFactory.create("Car"))

    repo.clear()

    assert repo.get_all() == []