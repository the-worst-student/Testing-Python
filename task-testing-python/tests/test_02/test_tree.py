import os
import tempfile

import pytest

from tree_utils_02.tree import Tree
from tree_utils_02.node import FileNode


@pytest.fixture
def temp_fs():
    with tempfile.TemporaryDirectory() as RootPath:
        APath = os.path.join(RootPath, "a.txt")
        with open(APath, "w") as File:
            File.write("abc")

        Dir1Path = os.path.join(RootPath, "dir1")
        os.mkdir(Dir1Path)

        BPath = os.path.join(Dir1Path, "b.txt")
        with open(BPath, "w") as File:
            File.write("abc")

        Dir2Path = os.path.join(Dir1Path, "dir2")
        os.mkdir(Dir2Path)

        ZPath = os.path.join(RootPath, "z.txt")
        with open(ZPath, "w") as File:
            File.write("z")

        MPath = os.path.join(RootPath, "m.txt")
        with open(MPath, "w") as File:
            File.write("mm")

        yield {
            "root": RootPath,
            "a": APath,
            "dir1": Dir1Path,
            "b": BPath,
            "dir2": Dir2Path,
            "z": ZPath,
            "m": MPath,
        }


def test_not_existing_path():
    with pytest.raises(AttributeError):
        Tree().get("no_such_path", dirs_only=False)


def test_file_allowed(temp_fs):
    Result = Tree().get(temp_fs["a"], dirs_only=False)

    assert isinstance(Result, FileNode)
    assert Result.name == "a.txt"
    assert Result.is_dir is False
    assert Result.children == []


def test_file_forbidden():
    with tempfile.TemporaryDirectory() as RootPath:
        FilePath = os.path.join(RootPath, "a.txt")
        with open(FilePath, "w") as File:
            File.write("abc")

        with pytest.raises(AttributeError):
            Tree().get(FilePath, dirs_only=True)


def test_full_tree_structure(temp_fs):
    Result = Tree().get(temp_fs["root"], dirs_only=False)

    assert Result.name == os.path.basename(temp_fs["root"])
    assert Result.is_dir is True

    Names = [Child.name for Child in Result.children]
    assert Names == ["a.txt", "dir1", "m.txt", "z.txt"]

    Dir1 = Result.children[1]
    assert Dir1.name == "dir1"
    assert Dir1.is_dir is True

    Dir1Names = [Child.name for Child in Dir1.children]
    assert Dir1Names == ["b.txt", "dir2"]

    BNode = Dir1.children[0]
    assert BNode.name == "b.txt"
    assert BNode.is_dir is False
    assert BNode.children == []

    Dir2 = Dir1.children[1]
    assert Dir2.name == "dir2"
    assert Dir2.is_dir is True
    assert Dir2.children == []


def test_dirs_only(temp_fs):
    Result = Tree().get(temp_fs["root"], dirs_only=True)

    assert Result.name == os.path.basename(temp_fs["root"])
    assert Result.is_dir is True

    Names = [Child.name for Child in Result.children]
    assert Names == ["dir1"]

    Dir1 = Result.children[0]
    assert Dir1.name == "dir1"
    assert Dir1.is_dir is True

    Dir1Names = [Child.name for Child in Dir1.children]
    assert Dir1Names == ["dir2"]


def test_dirs_only_only_files():
    with tempfile.TemporaryDirectory() as RootPath:
        FilePath = os.path.join(RootPath, "a.txt")
        with open(FilePath, "w") as File:
            File.write("abc")

        Result = Tree().get(RootPath, dirs_only=True)

        assert Result.is_dir is True
        assert Result.children == []


def test_filter_file():
    Node = FileNode(
        name="a.txt",
        is_dir=False,
        children=[]
    )

    Tree().filter_empty_nodes(Node)


def test_filter_root_error():
    Node = FileNode(
        name="root",
        is_dir=True,
        children=[]
    )

    with pytest.raises(ValueError):
        Tree().filter_empty_nodes(Node)


def test_remove_empty_dir():
    with tempfile.TemporaryDirectory() as RootPath:
        EmptyDir = os.path.join(RootPath, "empty_dir")
        os.makedirs(EmptyDir)

        Node = FileNode(
            name="empty_dir",
            is_dir=True,
            children=[]
        )

        Tree().filter_empty_nodes(Node, current_path=EmptyDir)

        assert not os.path.exists(EmptyDir)


def test_keep_non_empty_dir():
    with tempfile.TemporaryDirectory() as RootPath:
        DirPath = os.path.join(RootPath, "dir")
        os.makedirs(DirPath)

        FilePath = os.path.join(DirPath, "file.txt")
        with open(FilePath, "w") as File:
            File.write("x")

        Node = FileNode(
            name="dir",
            is_dir=True,
            children=[
                FileNode(
                    name="file.txt",
                    is_dir=False,
                    children=[]
                )
            ]
        )

        Tree().filter_empty_nodes(Node, current_path=DirPath)

        assert os.path.exists(DirPath)
        assert os.path.exists(FilePath)