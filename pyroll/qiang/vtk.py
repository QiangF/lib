import pyvista as pv
import numpy as np
import matplotlib.pyplot as plt

def polydata_with_values(output, node_labels, node_coords, values, elements):
    faces = []
    for e in elements:
        faces.append([len(e), ] + [node_labels.index(i) for i in e])

    mesh = pv.PolyData(node_coords, faces)
    mesh[output] = values
    return mesh
