from grid import Grid,GridUnit
from reportlab.lib.units import inch
from reportlab.lib import colors

class SpencerGrid1(Grid):
    """Grid found in Spencerian Penmanship copy book 1"""

    def __init__(self):
        tiny_width = 0.03
        cel = (1-tiny_width)/2.5

        gu = GridUnit(aspect=(23./32)/(19./64))
        for x in [0., cel, 2*cel, 2.5*cel, 1]:
            gu.add_vertical(x)
        for y in [0, 7./64, 19./64]:
            gu.add_horizontal(y / (19./64))

        Grid.__init__(self, gu, scale=(23./32) * inch)

    def draw(self):
        spencer_blue = colors.HexColor(0x63D8E7)  # light blue
        self.canv.setStrokeColor(spencer_blue)
        self.canv.setLineWidth(0.5)
        Grid.draw(self)

    @property
    def scaled_ylist(self):
        grid = Grid.scaled_ylist.fget(self)
        return grid + [grid[-1] + self.extra_height] # add extra row at the end

    @property
    def extra_height(self):
        return (7./64)*inch

class SpencerGrid2(Grid):
    """Grid found in Spencerian Penmanship copy book 2"""

    def __init__(self):
        tiny_width = 0.02

        gu = GridUnit(aspect=(1+3./16)/(3./16+9./32))
        for x in [0.,
                  tiny_width,
                  tiny_width + 1./8,
                  tiny_width + 1./4,
                  1 + 3./16]:
            gu.add_vertical(x/(1+3./16))
        for y in [0, 3./16, 3./16+9./32]:
            gu.add_horizontal(y / (3./16+9./32))

        Grid.__init__(self, gu, scale=(1 + 3./16) * inch)

    def draw(self):
        spencer_blue = colors.HexColor(0x63D8E7)  # light blue
        self.canv.setStrokeColor(spencer_blue)
        self.canv.setLineWidth(0.5)
        Grid.draw(self)

    @property
    def scaled_xlist(self):
        grid = Grid.scaled_xlist.fget(self)
        last = grid[-1]
        return grid + [last + (27./64)*inch, last + (27./64 + 0.5)*inch]

    @property
    def extra_width(self):
        return (0.5 + 27./64) * inch

    @property
    def scaled_ylist(self):
        grid = Grid.scaled_ylist.fget(self)
        return grid + [grid[-1] + self.extra_height] # add extra row at the end

    @property
    def extra_height(self):
        return (3./16)*inch

