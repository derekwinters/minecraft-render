"""The tavern from Python and from Mason, side by side, a diff overlay, and the
Mason file's own views.

    python -m blockrender scenes/greymantle/tavern/tavern_mason_compare.py

    out/tavern_mason_compare.png   the Python tavern (tavern_kit.build(), moved down
                                   by GROUND into the module frame) on the left and
                                   tavern.mason on the right, the same camera and
                                   scale, with the block-for-block result in the caption
    out/tavern_mason_diff.png      the Mason build with every differing cell marked:
                                   red = only in Python, magenta = differs or only in
                                   Mason (no marks when the two are identical)
    out/tavern_mason_*.png         the views on tavern.mason's views: line, among them
                                   the upper-floor cutaway (cutaway room upper storey)
    out/tavern_recipe_mason_compare.png, out/tavern_recipe_mason_diff.png
                                   the same pair for tavern_recipe.mason, the variant
                                   that leaves the timber frame's posts to the wall
                                   recipe (no posts in the back wall but the corners),
                                   seen from the back where it differs

Tiles go under out/_mason_compare/ (scratch, not renders).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                           # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import iso                              # noqa: E402
from blockrender.mason import compile_file               # noqa: E402
from blockrender.mason.views import render_views         # noqa: E402
import check_mason_identity as C                         # noqa: E402
import logging_hut_mason_compare as M                    # noqa: E402

YAW = 25                    # ESTIMATE (view only): as tavern.py's iso from the front


RECIPE_YAW = 35             # ESTIMATE (view only): from the back-right, onto the back wall
RECIPE_MASON = os.path.join(HERE, 'tavern_recipe.mason')


def main():
    os.makedirs(M.TILES, exist_ok=True)
    py = C.tavern_world()
    r = compile_file(C.TAVERN_MASON)
    M.compare(py, r, 'tavern_mason', 'Python: tavern_kit.py',
              'Mason: tavern/tavern.mason', 'Tavern', cam=iso('front-left', yaw=YAW))
    render_views(r, out=M.OUT)
    M.compare(py, compile_file(RECIPE_MASON), 'tavern_recipe_mason', 'Python: tavern_kit.py',
              'Mason: tavern/tavern_recipe.mason (the recipe alone)', 'Tavern, recipe variant',
              cam=iso('back-right', yaw=RECIPE_YAW))


if __name__ == '__main__':
    main()
