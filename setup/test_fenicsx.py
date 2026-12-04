"""Check that FEniCSx (dolfinx) is installed and working.

In VS Code, with the fenicsx-env Python selected, click the Run button.
In a terminal:  conda activate fenicsx-env,  then  python test_fenicsx.py

It solves  -Laplace(u) = -6  on the unit square with  u = 1 + x^2 + 2 y^2
on the boundary. That u is a quadratic polynomial, so degree-2 Lagrange
elements reproduce it exactly: the error should be at rounding level (~1e-14).
It also saves a picture of the solution, fenicsx_test.png, next to this file.
"""

import sys
from pathlib import Path

import numpy as np
from mpi4py import MPI
from petsc4py import PETSc

import dolfinx
import ufl
from dolfinx import default_scalar_type, fem, mesh
from dolfinx.fem.petsc import LinearProblem

comm = MPI.COMM_WORLD


def say(*args):
    if comm.rank == 0:
        print(*args, flush=True)


say(f"Python   {sys.version.split()[0]}")
say(f"dolfinx  {dolfinx.__version__}")
say(f"PETSc    {'.'.join(str(n) for n in PETSc.Sys.getVersion())}")
say(f"MPI      {comm.size} process(es)")

# Mesh and function space: 16 x 16 squares, each cut into two triangles; P2 elements
domain = mesh.create_unit_square(comm, 16, 16)
V = fem.functionspace(domain, ("Lagrange", 2))


def u_exact(x):
    return 1 + x[0] ** 2 + 2 * x[1] ** 2


# Dirichlet condition u = u_exact on the whole boundary
u_D = fem.Function(V)
u_D.interpolate(u_exact)
tdim = domain.topology.dim
domain.topology.create_connectivity(tdim - 1, tdim)
boundary_facets = mesh.exterior_facet_indices(domain.topology)
boundary_dofs = fem.locate_dofs_topological(V, tdim - 1, boundary_facets)
bc = fem.dirichletbc(u_D, boundary_dofs)

# Weak form:  int grad(u) . grad(v) dx = int f v dx,  with f = -Laplace(u_exact) = -6
u = ufl.TrialFunction(V)
v = ufl.TestFunction(V)
f = fem.Constant(domain, default_scalar_type(-6.0))
a = ufl.inner(ufl.grad(u), ufl.grad(v)) * ufl.dx
L = f * v * ufl.dx

problem = LinearProblem(
    a,
    L,
    bcs=[bc],
    petsc_options_prefix="install_check_",
    petsc_options={"ksp_type": "preonly", "pc_type": "lu", "pc_factor_mat_solver_type": "mumps"},
)
uh = problem.solve()

# L2 error over the domain, and largest error at the degrees of freedom
x = ufl.SpatialCoordinate(domain)
u_ufl = 1 + x[0] ** 2 + 2 * x[1] ** 2
err_local = fem.assemble_scalar(fem.form((uh - u_ufl) ** 2 * ufl.dx))
error_L2 = np.sqrt(comm.allreduce(err_local, op=MPI.SUM))
error_max = comm.allreduce(np.max(np.abs(uh.x.array - u_D.x.array)), op=MPI.MAX)

say(f"L2 error  {error_L2:.2e}")
say(f"max error {error_max:.2e}")

# Picture of the solution (serial runs only). Uses the Agg backend, so it
# needs no screen: works in WSL, Docker and over SSH.
if comm.size == 1:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.tri as mtri

    xy = V.tabulate_dof_coordinates()[:, :2]
    tri = mtri.Triangulation(xy[:, 0], xy[:, 1])
    fig, ax = plt.subplots(figsize=(5, 4.2))
    cs = ax.tricontourf(tri, uh.x.array.real, levels=20, cmap="viridis")
    fig.colorbar(cs, ax=ax, label="u")
    ax.set_aspect("equal")
    ax.set_title("FEniCSx install check: u = 1 + x^2 + 2y^2")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    out = Path(__file__).with_name("fenicsx_test.png")
    fig.savefig(out, dpi=120, bbox_inches="tight")
    say(f"Saved plot to {out}")

if error_L2 < 1e-10 and error_max < 1e-10:
    say("OK: FEniCSx works.")
else:
    say("FAILED: the error is too large; something is wrong with the install.")
    sys.exit(1)
