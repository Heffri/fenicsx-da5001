"""Check that plots work: draws a FEniCSx mesh with pyvista.

Click the Run button (or: python plot_check.py). A window with the mesh
opens; close it to let the script finish.
"""

import pyvista
from mpi4py import MPI

from dolfinx import mesh, plot

domain = mesh.create_unit_square(MPI.COMM_WORLD, 8, 8)
grid = pyvista.UnstructuredGrid(*plot.vtk_mesh(domain))

plotter = pyvista.Plotter()
plotter.add_mesh(grid, show_edges=True, color="lightsteelblue")
plotter.view_xy()
plotter.show()
