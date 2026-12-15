import os
import shutil


def copy_static(source_dir, dest_dir):
    """Replace dest_dir with a fresh recursive copy of source_dir."""
    if not os.path.isdir(source_dir):
        raise ValueError(f'source directory "{source_dir}" does not exist')

    source_abs = os.path.abspath(source_dir)
    dest_abs = os.path.abspath(dest_dir)
    # Deleting the destination must never be able to delete the source
    if source_abs == dest_abs or source_abs.startswith(dest_abs + os.sep):
        raise ValueError(
            f'destination "{dest_dir}" must not be the source "{source_dir}" or contain it'
        )

    if os.path.exists(dest_dir):
        print(f"Deleting {dest_dir}")
        shutil.rmtree(dest_dir)

    copy_files_recursive(source_dir, dest_dir)


def copy_files_recursive(source_dir, dest_dir):
    if not os.path.exists(dest_dir):
        os.mkdir(dest_dir)

    for name in os.listdir(source_dir):
        from_path = os.path.join(source_dir, name)
        dest_path = os.path.join(dest_dir, name)
        print(f" * {from_path} -> {dest_path}")
        if os.path.isfile(from_path):
            shutil.copy(from_path, dest_path)
        else:
            copy_files_recursive(from_path, dest_path)
