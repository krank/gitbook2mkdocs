# gitbook2mkdocs

This is a python script to convert a gitbook project for use with Zensical (Material for mkdocs).

It's quite opinionated and tailored to my specific use case.

It's always work in progress.

Material for mkdocs is being deprecated because of upstream chnges to mdocs, so it's recommended to migrate to Zensical. Will this project change name? Maybe, we'll see.

## Preparations

Create a Zensical project. dd the following to the .gitignore:

```
site
docs
assets.json
```

Publish the repo to Github; make sure it's added to the list of repos Gitbook can sync to.

In Gitbook, set up github sync, and specify the new repo as the target. Important: Set "./src" as the target directory, so Gitbook doesn't put files in the repo's root directory. This will be the *source* folder for gtbook2mkdocs.

Add gitbook2mkdocs as a git submodule (```git submodule add https://github.com/krank/gitbook2mkdocs```).

Change your workflow yml code:
- Modify the **checkout** action to use submodules
  ```
  - uses: actions/checkout@v7
    with:
      submodules: 'true'
  ```
- Insert a new **run** step between pip install and zensical run
  ```
    - run: pip install zensical
    - run: python gitbook2mkdocs/gitbook2mkdocs.py
    - run: zensical build --clean
  ```

## Testing locally

Run the gitbook2mkdocs script (```python ./gitbook2mkdocs/gitbook2mkdocs```). If it's run in the zensical project folder (with an src subfolder), it should use it automatically and not require any additional commandline switches. Output will be a "docs" subfolder.

Then you can install zensical locally and ```zensical serve``` to test build and preview the site.

## Extra folder

If there's an "extra" folder, it's contents will be copied to the "docs" folder. This is useful because "docs" will be deleted and rebuilt every time the script runs. So things like icons and style sheets etc should go there.

## Usage

```
usage: gitbook2mkdocs.py [-h] [--generate-nav {True,False}] [source_path] [target_path]

positional arguments:
  source_path
  target_path

options:
  -h, --help            show this help message and exit
  --generate-nav, -n {True,False}
                        Using SUMMARY.md, generate .nav.yml files for root and all subdirectories. Used by awesome-nav plugin
```