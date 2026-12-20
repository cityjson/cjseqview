import numpy as np


def transform_vertices(vertices, header):
    """Apply the CityJSON header transform, or leave coordinates as-is.

    The ``transform`` member is optional in CityJSON and CityJSONSeq. When it
    is absent, vertices are already stored as regular (floating point)
    coordinates.
    """
    transform = header.get("transform")
    if transform is None:
        scale = (1.0, 1.0, 1.0)
        translate = (0.0, 0.0, 0.0)
    else:
        scale = transform["scale"]
        translate = transform["translate"]

    return np.asarray(
        [
            [
                each[0] * scale[0] + translate[0],
                each[1] * scale[1] + translate[1],
                each[2] * scale[2] + translate[2],
            ]
            for each in vertices
        ],
        dtype=np.float64,
    )
