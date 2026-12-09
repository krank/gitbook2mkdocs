import shutil
import urllib.parse
from pathlib import Path
import ux

Asset_dict_type = dict[str, Path]

class Assets:
    assets_dict: Asset_dict_type = {}  # static class variable

    @staticmethod
    def add_asset_file(file: Path, rename: bool) -> Path:
        if file.name not in Assets.assets_dict:
            if rename:
                asset_index = len(Assets.assets_dict) + 1
                Assets.assets_dict[file.name] = Path(f'image-{asset_index}{file.suffix}')
            else:
                Assets.assets_dict[file.name] = Path(file.name)
        
        return file.parent / Assets.assets_dict[file.name]

    @staticmethod
    def copy_assets(full_asset_sourcedir: Path, full_asset_targetdir: Path):

        ux.print(f"Creating asset directory {full_asset_targetdir}")

        full_asset_targetdir.mkdir(parents=True, exist_ok=True)

        # Copy and rename assets used in md-pages

        ux.print("\nStarting renaming and copying assets ...")

        if full_asset_sourcedir.exists():

            for original_name, new_name in Assets.assets_dict.items():

                # First decode html-entities
                original_name = urllib.parse.unquote(original_name)

                ux.print(f" {original_name} >> {new_name}")

                # Prep new full names including paths
                full_original_name = full_asset_sourcedir / original_name
                full_new_name = full_asset_targetdir / new_name

                # Check if image exists with html-entities name

                if full_original_name.exists():
                    shutil.copy(str(full_original_name), str(full_new_name))

                else:
                    ux.print(f" ... missing: {full_original_name}")

            ux.print(f"... all {len(Assets.assets_dict)} assets renamed and copied")

        else:
            ux.print(f"... could not copy assets to {full_asset_targetdir}")
