import os
import tempfile
import unittest

from copystatic import copy_static


def write(path, content, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(content)


def read(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


def tree(root):
    found = []
    for folder, _dirs, files in os.walk(root):
        rel = os.path.relpath(folder, root)
        found.append(rel)
        for name in files:
            found.append(os.path.normpath(os.path.join(rel, name)))
    return sorted(found)


class TestCopyStatic(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.src = os.path.join(self.tmp.name, "static")
        self.dst = os.path.join(self.tmp.name, "public")

    def test_copies_files_and_nested_directories(self):
        write(os.path.join(self.src, "index.css"), "body {}")
        write(os.path.join(self.src, "images", "pic.png"), "png", "w")
        write(os.path.join(self.src, "a", "b", "c", "deep.txt"), "deep")
        copy_static(self.src, self.dst)
        self.assertEqual(tree(self.dst), tree(self.src))
        self.assertEqual(read(os.path.join(self.dst, "a", "b", "c", "deep.txt")), "deep")

    def test_deletes_old_destination_contents(self):
        write(os.path.join(self.src, "new.txt"), "new")
        write(os.path.join(self.dst, "stale.txt"), "stale")
        write(os.path.join(self.dst, "old_dir", "old.txt"), "old")
        copy_static(self.src, self.dst)
        self.assertEqual(tree(self.dst), [".", "new.txt"])

    def test_creates_destination_when_missing(self):
        write(os.path.join(self.src, "x.txt"), "x")
        self.assertFalse(os.path.exists(self.dst))
        copy_static(self.src, self.dst)
        self.assertEqual(read(os.path.join(self.dst, "x.txt")), "x")

    def test_binary_files_are_copied_byte_for_byte(self):
        data = bytes(range(256)) * 10
        write(os.path.join(self.src, "images", "blob.bin"), data, "wb")
        copy_static(self.src, self.dst)
        self.assertEqual(read(os.path.join(self.dst, "images", "blob.bin"), "rb"), data)

    def test_empty_subdirectories_are_copied(self):
        os.makedirs(os.path.join(self.src, "empty", "nested"))
        copy_static(self.src, self.dst)
        self.assertTrue(os.path.isdir(os.path.join(self.dst, "empty", "nested")))

    def test_source_is_left_untouched(self):
        write(os.path.join(self.src, "keep.txt"), "keep")
        before = tree(self.src)
        copy_static(self.src, self.dst)
        self.assertEqual(tree(self.src), before)
        self.assertEqual(read(os.path.join(self.src, "keep.txt")), "keep")

    def test_running_twice_gives_the_same_result(self):
        write(os.path.join(self.src, "a", "f.txt"), "f")
        copy_static(self.src, self.dst)
        copy_static(self.src, self.dst)
        self.assertEqual(tree(self.dst), tree(self.src))

    def test_missing_source_raises_and_keeps_destination(self):
        write(os.path.join(self.dst, "precious.txt"), "keep me")
        with self.assertRaises(ValueError):
            copy_static(os.path.join(self.tmp.name, "nope"), self.dst)
        self.assertEqual(read(os.path.join(self.dst, "precious.txt")), "keep me")

    def test_destination_equal_to_source_is_refused(self):
        write(os.path.join(self.src, "keep.txt"), "keep")
        with self.assertRaises(ValueError):
            copy_static(self.src, self.src)
        self.assertEqual(read(os.path.join(self.src, "keep.txt")), "keep")

    def test_destination_containing_source_is_refused(self):
        inner = os.path.join(self.dst, "static")
        write(os.path.join(inner, "keep.txt"), "keep")
        with self.assertRaises(ValueError):
            copy_static(inner, self.dst)
        self.assertEqual(read(os.path.join(inner, "keep.txt")), "keep")


if __name__ == "__main__":
    unittest.main()
