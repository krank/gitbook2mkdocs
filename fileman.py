import shutil
from pathlib import Path

import ux

Asset_dict_type = dict[str, str]


def copy_files(
    docs_source_dir: Path, docs_target_dir: Path
):

    # Delete target dir
    if docs_target_dir.exists():
        shutil.rmtree(docs_target_dir)
        ux.print(f"... deleted: {docs_target_dir}")

    if not docs_target_dir.exists():
        ux.print("== Copying files and folders ==")

        # Copy all md files
        for md_file in docs_source_dir.glob("**/*.md"):

            source_file = md_file

            # Remove root sourc folder, generate target file name

            md_file = md_file.relative_to(docs_source_dir)
            target_file = docs_target_dir / md_file

            # Ignore files in folders starting with .

            if str(md_file).startswith("."):
                continue

            # Create directory if it doesn't exist

            target_file.parent.mkdir(parents=True, exist_ok=True)

            # frontmatter = read_gitbook_frontmatter(source_file)

            shutil.copy(source_file, target_file)

            ux.print(f" {source_file} >> {target_file}")

        ux.print("... done copying md-pages tree")

    else:

        ux.print("Aborting!")
        exit()

def copy_extra_files(docs_target_dir: Path, extra_source_dir: Path):
    if extra_source_dir.exists():
        ux.print("Copying extra files")

        for source_file in extra_source_dir.glob("**/*"):

            # Don't need to copy directories
            if source_file.is_dir():
                continue

            target_file: Path = docs_target_dir / source_file.relative_to(
                extra_source_dir
            )

            ux.print(f" {source_file} >> {target_file}")

            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source_file, target_file)

        ux.print("...copied extra files")

    else:
        ux.print(
            f"'Extra' file directory \"{extra_source_dir}\" not found, skipping..."
        )
