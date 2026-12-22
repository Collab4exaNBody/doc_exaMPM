# pvbatch render_rotating_drum.py <run dir> <frames dir> <step stride> [--dt 5e-5] [--vmax 1e4] [--title "..."] [steps...]
# One 640x640 PNG per output step of example/rotating_drum (multiple of <step stride>, or the listed steps): material
# points colored by the von Mises stress (0 to vmax Pa) and the drum, semi-transparent, whose edges turn with it.
# dt = time step of the deck (labels t = step dt): 5e-5 for rotating_drum.msp, 2e-4 with rotating_drum_soft.msp.
# Picture and GIF from the frames (ImageMagick), see docs/User/Outputs/visualization.md. Render whole sequences: the
# first frame of a ParaView session is drawn slightly differently, so a frame rendered alone differs from the GIF.
import sys, os, glob, argparse
from paraview.simple import *

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("out")
ap.add_argument("stride", type=int)
ap.add_argument("steps", type=int, nargs="*")
ap.add_argument("--dt", type=float, default=5.0e-5)
ap.add_argument("--vmax", type=float, default=1.0e4)
ap.add_argument("--title", default="rotating drum, 2 rad/s")
args = ap.parse_args()
run, out, stride, only, dt, vmax = args.run, args.out, args.stride, args.steps, args.dt, args.vmax
pv = os.path.join(run, "mpm_paraview")
os.makedirs(out, exist_ok=True)
steps = sorted(int(f.split("_")[-1][:-5]) for f in glob.glob(pv + "/mpm_*.pvtp"))
if not steps:
    sys.exit("render_rotating_drum: no %s/mpm_*.pvtp file (run not finished, or wrong run dir?)" % pv)
steps = only if only else [s for s in steps if s % stride == 0]

view = CreateView("RenderView")
view.ViewSize = [640, 640]
view.Background = [1, 1, 1]
try:
    view.UseColorPaletteForBackground = 0
except Exception:
    pass
view.OrientationAxesVisibility = 0
view.CameraPosition = [0.55 + 0.75, 0.55 + 0.55, 2.45]
view.CameraFocalPoint = [0.55, 0.53, 0.275]
view.CameraViewUp = [0, 1, 0]
view.CameraViewAngle = 26

lut = GetColorTransferFunction("von_mises")
try:
    lut.ApplyPreset("Viridis (matplotlib)", True)
except RuntimeError:  # renamed in ParaView 6
    lut.ApplyPreset("Viridis", True)
lut.AutomaticRescaleRangeMode = "Never"
lut.RescaleTransferFunction(0.0, vmax)
bar = GetScalarBar(lut, view)
bar.Title = "von Mises (Pa)"
bar.ComponentTitle = ""
bar.TitleColor = bar.LabelColor = [0, 0, 0]
bar.WindowLocation = "Any Location"
bar.Orientation = "Horizontal"
bar.Position = [0.3, 0.02]
bar.ScalarBarLength = 0.4
bar.LabelFormat = "%-#.0f"
bar.AddRangeLabels = 0

text = Text()
textd = Show(text, view)
textd.Color = [0, 0, 0]
textd.FontSize = 16
textd.WindowLocation = "Upper Left Corner"

prev = []
for s in steps:
    for p in prev:
        Delete(p)
    mp = XMLPartitionedPolydataReader(FileName=[pv + "/mpm_%09d.pvtp" % s])
    vm = Calculator(Input=mp, ResultArrayName="von_mises")
    vm.Function = ("sqrt(0.5*((mp_stress_0-mp_stress_4)^2+(mp_stress_4-mp_stress_8)^2+(mp_stress_8-mp_stress_0)^2)"
                   "+3*(mp_stress_1^2+mp_stress_2^2+mp_stress_5^2))")
    d = Show(vm, view)
    d.SetRepresentationType("Point Gaussian")
    d.GaussianRadius = 0.0065  # MP size / 2
    d.ShaderPreset = "Sphere"
    ColorBy(d, ("POINTS", "von_mises"))
    d.LookupTable = lut
    lut.RescaleTransferFunction(0.0, vmax)  # ColorBy rescales
    d.SetScalarBarVisibility(view, True)

    ob = LegacyVTKReader(FileNames=[pv + "/obstacles_%09d.vtk" % s])
    od = Show(ob, view)
    od.SetRepresentationType("Surface With Edges")
    ColorBy(od, None)
    od.DiffuseColor = od.AmbientColor = [0.75, 0.75, 0.8]
    od.EdgeColor = [0.25, 0.25, 0.35]
    od.Opacity = 0.35
    prev = [od, ob, d, vm, mp]

    text.Text = "%s    t = %.2f s" % (args.title, s * dt)
    Render(view)
    SaveScreenshot(os.path.join(out, "frame_%09d.png" % s), view, ImageResolution=[640, 640])
