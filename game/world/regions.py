"""Destinations sharing the same geographic reference frame."""

from game.core.data import load_data
from game.world import casterly, eyrie, high_tide, storms_end, winterfell
from game.world.realms import Realm

BUILDERS = {
    module.__name__.split(".")[-1]: module
    for module in (casterly, eyrie, high_tide, storms_end)
}


def load_realm(record):
    fields = dict(record)
    fields["castle"] = BUILDERS[fields["castle"]]
    for key in ("ATLAS", "CAPTION", "FOG", "direction", "palette"):
        fields[key] = tuple(fields[key])
    fields["land"] = tuple(map(tuple, fields["land"]))
    return Realm(**fields)


ROUTES = tuple(load_realm(fields) for fields in load_data("worlds/realms.json"))
REGIONS = (winterfell, *ROUTES)
