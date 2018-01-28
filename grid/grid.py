import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import Flowable, SimpleDocTemplate


# Helper
def _coords_equal(x, y):
    _COORD_TOL = 1e-7
    return abs(x - y) < _COORD_TOL


class GridUnit:
    """ Represents a single grid unit

    Measured in arbitrary units to be scaled later. Both vertical and horizontal
    scales are 0.0 - 1.0.

    """

    def __init__(self, aspect, scale=1.0):
        """
        :param aspect: aspect ratio (w/h)
        """
        self.aspect = aspect
        self._xscale = scale
        self._yscale = scale/aspect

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

    @property
    def scale(self):
        return self._xscale

    @scale.setter
    def scale(self, new_scale):
        self._xscale = new_scale
        self._yscale = new_scale / self.aspect

    @scale.deleter
    def scale(self):
        del self._xscale
        del self._yscale

    @staticmethod
    def _scaled_list(lst, scale):
        return [scale * ll for ll in lst]

    @property
    def scaled_xlist(self):
        return self._scaled_list(self.xlist, self.scale)

    @property
    def scaled_ylist(self):
        return self._scaled_list(self.ylist, self.scale / self.aspect)

    @property
    def width(self):
        return self.scale

    @property
    def height(self):
        return self.width / self.aspect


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
        xlist = self.scaled_xlist
        ylist = self.scaled_ylist
        self.canv.grid(xlist, ylist)

    def wrap(self, availWidth, availHeight):
        """Compute size we will use that fits in the available space
        :param availWidth: Available width for display
        :param availHeight: Available height for display
        :return: [actualWidth, actualHeight]
        """
        # Compute number of horizontal / vertical cells that will fit
        self.grid_unit.scale = self.scale
        cell_width = self.grid_unit.width
        cell_height = self.grid_unit.height

        # Refuse to render if we cannot fit at least one cell in each
        # direction. Hopefully we'll be bumped to a page with more space.
        min_width = cell_width + self.extra_width
        min_height = cell_height + self.extra_height

        self.nh = int((availWidth-self.extra_width) / cell_width)
        self.nv = int((availHeight-self.extra_height) / cell_height)
        (width, height) =  [max(min_width, self.extra_width + self.nh * cell_width),
                            max(min_height, self.extra_height + self.nv * cell_height)]
        return (width, height)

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

    @property
    def scaled_xlist(self):
        unit_xlist = self.grid_unit.scaled_xlist
        unit_width = self.grid_unit.width
        return self._repeat_unit(self.nh, unit_xlist, unit_width)

    @property
    def scaled_ylist(self):
        unit_ylist = self.grid_unit.scaled_ylist
        unit_height = self.grid_unit.height
        return self._repeat_unit(self.nv, unit_ylist, unit_height)

    @property
    def extra_width(self):
        return 0

    @property
    def extra_height(self):
        return 0


class GridDocTemplate(SimpleDocTemplate):
    _argDefaults = {
        'pagesize': letter,
        'leftMargin': 0.1*inch,
        'rightMargin': 0.1*inch,
        'topMargin': 0.25*inch,
        'bottomMargin': 0.5*inch,
        'author': 'Jennifer Richards',
        'creator': 'Grid.py',
        'title': 'Grid',
        'subject': 'Grid',
        'keywords': ['grid'],
        'allowSplitting': 0
    }

    def __init__(self, filename, **kw):
        for (k,v) in self._argDefaults.iteritems():
            kw.setdefault(k, v)
        SimpleDocTemplate.__init__(self, filename, **kw)

def renderPdf(filename, GridClass, pages=1, **kw):
    doc_template = GridDocTemplate(filename, **kw)
    doc_template.build([GridClass() for pg in range(pages)])
