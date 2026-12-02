"""The lands, in the order the app travels through them."""

from .city import winter_city
from .coast import the_coast
from .plain import open_plain
from .pine import pine_hills
from .snow import snow_pass
from .town import old_town

LANDS = [pine_hills, open_plain, the_coast, old_town, snow_pass, winter_city]
