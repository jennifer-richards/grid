from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Flowable, SimpleDocTemplate
from math import floor


# Helper
def _coords_equal(x, y):
    _COORD_TOL = 1e-7
    return abs(x - y) < _COORD_TOL


class GridUnit:
    """ Represents a single grid unit

    Measured in arbitrary units to be scaled later. Both vertical and horizontal
    scales are 0.0 - 1.0.

    """

    def __init__(self, aspect=2.0):
        """
        :param aspect: aspect ratio (w/h)
        """
        self.aspect = aspect
        self.xlist = []
        self.ylist = []

    def add_horizontal(self, y):
        """Add a horizontal line

        :param y: vertical coordinate
        :return: None
        """
        if y < 0 or y > 1:
            raise ValueError('Coordinate outside [0,1] range.')
        self.ylist.append(y)

    def add_vertical(self, x):
        """Add a vertical line

        :param x: horizontal coordinate
        :return: None
        """
        if x < 0 or x > 1:
            raise ValueError('Coordinate outside [0,1] range.')
        self.xlist.append(x)

    @staticmethod
    def _scaled_list(lst, scale):
        return [scale * ll for ll in lst]

    def scaled_xlist(self, scale):
        return self._scaled_list(self.xlist, scale)

    def scaled_ylist(self, scale):
        return self._scaled_list(self.ylist, scale / self.aspect)

    @staticmethod
    def width(scale=1.0):
        return scale

    def height(self, scale=1.0):
        return scale / self.aspect


# noinspection PyPep8Naming
class Grid(Flowable):
    def __init__(self, grid_unit, scale=inch, hAlign='CENTER'):
        Flowable.__init__(self)
        self.scale = scale
        self.grid_unit = grid_unit
        self.canvas = None
        self.nh = None
        self.nv = None
        self.hAlign = hAlign

    ###########################################################
    # Flowable interface
    def draw(self):
        """Draw on self.canv
        :return: None
        """
        xlist = self.scaled_xlist(self.scale)
        ylist = self.scaled_ylist(self.scale)
        self.canv.grid(xlist, ylist)

    def wrap(self, availWidth, availHeight):
        """Compute size we will use that fits in the available space
        :param availWidth: Available width for display
        :param availHeight: Available height for display
        :return: [actualWidth, actualHeight]
        """
        # Compute number of horizontal / vertical cells that will fit
        cell_width = self.grid_unit.width(self.scale)
        cell_height = self.grid_unit.height(self.scale)

        self.nh = int(floor(availWidth / cell_width))
        self.nv = int(floor(availHeight / cell_height))
        return [self.nh * cell_width,
                self.nv * cell_height]

    def split(self, availWidth, availHeight):
        """Not implemented, returns []"""
        return []

    ###########################################################
    # Actual class stuff
    #
    @staticmethod
    def _repeat_unit(reps, coords, width):
        """Repeat the coords list

        Avoids duplicate start/end coordinates when repeating.

        :param reps: Number of repetitions
        :param coords: List of 1-d coordinates (in range 0-width)
        :param width:  Width of each unit
        """
        sorted_coords = sorted(coords)

        # If we have lines at both both 0 and the max width,
        # these will be doubled when repeating. In that case,
        # skip lines at the max width and append one at the very
        # end.
        skip_end_coord = False
        if _coords_equal(sorted_coords[0], 0):
            if _coords_equal(sorted_coords[-1], width):
                skip_end_coord = True
        result = []
        for n in range(reps):
            result.extend(
                [xx + n * width
                 for xx in sorted_coords
                 if not (skip_end_coord and _coords_equal(xx, width))]
            )
        if skip_end_coord:
            result.append(reps * width)
        return result

    def scaled_xlist(self, scale):
        unit_xlist = self.grid_unit.scaled_xlist(scale)
        unit_width = self.grid_unit.width(scale)
        return self._repeat_unit(self.nh, unit_xlist, unit_width)

    def scaled_ylist(self, scale):
        unit_ylist = self.grid_unit.scaled_ylist(scale)
        unit_height = self.grid_unit.height(scale)
        return self._repeat_unit(self.nv, unit_ylist, unit_height)


class SpencerGrid1(Grid):
    """Grid found in Spencerian Penmanship copy book 1"""

    def __init__(self):
        gu = GridUnit(aspect=0.7 / 0.3)
        for x in [0, 0.26, 0.52, 0.68, 0.7]:
            gu.add_vertical(x / 0.7)
        for y in [0, 0.1, 0.3]:
            gu.add_horizontal(y / 0.3)

        Grid.__init__(self, gu, scale=0.7 * inch)

    def draw(self):
        spencer_blue = colors.HexColor(0x6dc9e7)
        self.canv.setStrokeColor(spencer_blue)
        Grid.draw(self)


def main():
    g = SpencerGrid1()

    doc = SimpleDocTemplate("grid.pdf", pagesize=letter)

    doc.build([g])


if __name__ == '__main__':
    main()
