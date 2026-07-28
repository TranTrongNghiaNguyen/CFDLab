from cfdlab.project.factory import ProjectFactory


def test_factory_create_project():
    project = ProjectFactory.create("Wing")

    assert project.name == "Wing"