from cfdlab.project.manager import ProjectManager


def test_create_project():
    manager = ProjectManager()

    project = manager.create_project("Wing")

    assert project.name == "Wing"


def test_get_project():
    manager = ProjectManager()

    project = manager.create_project("Wing")

    assert manager.get_project(project.id) == project


def test_list_projects():
    manager = ProjectManager()

    manager.create_project("Wing")
    manager.create_project("Car")

    assert len(manager.list_projects()) == 2


def test_delete_project():
    manager = ProjectManager()

    project = manager.create_project("Wing")

    manager.delete_project(project.id)

    assert manager.get_project(project.id) is None


def test_clear_projects():
    manager = ProjectManager()

    manager.create_project("Wing")
    manager.create_project("Car")

    manager.clear_projects()

    assert manager.list_projects() == []