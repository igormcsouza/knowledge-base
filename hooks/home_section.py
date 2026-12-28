"""Group the root-level pages under one "Home" tab, keeping their URLs.

MkDocs has no way to do this without a hand-written ``nav:`` listing every page.
"""

from mkdocs.structure.nav import Section

HOME_PAGES = ("index.md", "contributing.md", "getting-started.md")


def on_nav(nav, config, files):
    pages = {item.file.src_uri: item for item in nav.items if item.is_page}
    children = [pages[name] for name in HOME_PAGES]
    home = Section("Home", children)
    for page in children:
        page.parent = home
    nav.items = [home] + [item for item in nav.items if item not in children]
    return nav
