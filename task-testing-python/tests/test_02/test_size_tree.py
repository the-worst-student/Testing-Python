import os
import tempfile

import pytest

from tree_utils_02.size_tree import SizeTree, BLOCK_SIZE
from tree_utils_02.size_node import FileSizeNode


@pytest.fixture
def temp_fs():
    with tempfile.TemporaryDirectory() as RootPath:
        APath = os.path.join(RootPath, "a.txt")
        with open(APath, "w") as File:
            File.write("abc")

        BPath = os.path.join(RootPath, "b.txt")
        with open(BPath, "w") as File:
            File.write("hello")

        DirPath = os.path.join(RootPath, "dir")
        os.mkdir(DirPath)

        CPath = os.path.join(DirPath, "c.txt")
        with open(CPath, "w") as File:
            File.write("xx")

        yield {
            "root": RootPath,
            "a": APath,
            "b": BPath,
            "dir": DirPath,
            "c": CPath,
        }


def test_file_size(temp_fs):
    Result = SizeTree().get(temp_fs["a"], dirs_only=False)

    assert isinstance(Result, FileSizeNode)
    assert Result.name == "a.txt"
    assert Result.is_dir is False
    assert Result.children == []
    assert Result.size == 3


def test_empty_dir_size():
    with tempfile.TemporaryDirectory() as RootPath:
        Result = SizeTree().get(RootPath, dirs_only=False)

        assert isinstance(Result, FileSizeNode)
        assert Result.name == os.path.basename(RootPath)
        assert Result.is_dir is True
        assert Result.children == []
        assert Result.size == BLOCK_SIZE


def test_dir_with_files_size(temp_fs):
    Result = SizeTree().get(temp_fs["root"], dirs_only=False)

    ChildrenByName = {Child.name: Child for Child in Result.children}

    assert ChildrenByName["a.txt"].size == 3
    assert ChildrenByName["b.txt"].size == 5


def test_nested_dir_size(temp_fs):
    Result = SizeTree().get(temp_fs["root"], dirs_only=False)

    DirNode = [Child for Child in Result.children if Child.name == "dir"][0]
    CNode = DirNode.children[0]

    assert CNode.name == "c.txt"
    assert CNode.is_dir is False
    assert CNode.size == 2

    assert DirNode.name == "dir"
    assert DirNode.is_dir is True
    assert DirNode.size == BLOCK_SIZE + 2


def test_total_size(temp_fs):
    Result = SizeTree().get(temp_fs["root"], dirs_only=False)

    ChildrenByName = {Child.name: Child for Child in Result.children}
    DirNode = ChildrenByName["dir"]

    ExpectedSize = BLOCK_SIZE + 3 + 5 + DirNode.size

    assert Result.size == ExpectedSize


def test_dirs_only_size(temp_fs):
    Result = SizeTree().get(temp_fs["root"], dirs_only=True)

    assert Result.is_dir is True

    Names = [Child.name for Child in Result.children]
    assert Names == ["dir"]

    DirNode = Result.children[0]
    assert DirNode.name == "dir"
    assert DirNode.is_dir is True
    assert DirNode.size == BLOCK_SIZE

    assert Result.size == BLOCK_SIZE + BLOCK_SIZE