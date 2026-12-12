# pvbatch render_planar_impact.py <mpm_paraview dir> <out prefix> <step> [<step> ...]
# Side view of the planar impact sample (example/planar_impact): one box per material point (cross-section enlarged
# K times), coloured by the mean stress; one picture per step, <out prefix>_<step>.png. compose_planar_impact.py stacks them.
import sys
import os
from paraview.simple import *

pv, prefix, steps = sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3:]]
SIZE = 10.0e-6      # MP side
K = 6.0             # cross-section stretch (display only)
PMAX = 7.0e9        # colour scale (Pa)

view = CreateView("RenderView")
view.ViewSize = [2400, 330]
view.OrientationAxesVisibility = 0
view.Background = [1, 1, 1]
try:
    view.UseColorPaletteForBackground = 0
except Exception:
    pass
view.EnableRenderOnInteraction = 0

for step in steps:
    for s in list(GetSources().values()):
        Delete(s)
    mps = XMLPartitionedPolydataReader(FileName=[os.path.join(pv, "mpm_%09d.pvtp" % step)])
    p = Calculator(Input=mps, ResultArrayName="p", Function="-(mp_stress_0+mp_stress_4+mp_stress_8)/3")
    t = Transform(Input=p)
    t.Transform.Scale = [1.0, K, K]
    g = Glyph(Input=t, GlyphType="Box")
    g.GlyphType.XLength = SIZE
    g.GlyphType.YLength = SIZE * K
    g.GlyphType.ZLength = SIZE * K
    g.ScaleArray = ["POINTS", "No scale array"]
    g.ScaleFactor = 1.0
    g.OrientationArray = ["POINTS", "No orientation array"]
    g.GlyphMode = "All Points"
    d = Show(g, view)
    ColorBy(d, ("POINTS", "p"))
    lut = GetColorTransferFunction("p")
    try:
        lut.ApplyPreset("Plasma (matplotlib)", True)
    except RuntimeError:
        lut.ApplyPreset("Plasma", True)
    lut.RescaleTransferFunction(0.0, PMAX)
    d.SetScalarBarVisibility(view, False)
    d.Ambient = 0.25
    d.Diffuse = 0.85
    d.Specular = 0.15
    d.SpecularPower = 40.0
    # rigid plane: a grey slab at the left face position (x = 0.2 mm in the deck)
    plane = Box(XLength=0.06e-3, YLength=SIZE * 4 * K * 1.6, ZLength=SIZE * 4 * K * 1.6)
    b = t.GetDataInformation().GetBounds()
    plane.Center = [0.2e-3 - 0.03e-3, 0.5 * (b[2] + b[3]), 0.5 * (b[4] + b[5])]
    dp_ = Show(plane, view)
    dp_.DiffuseColor = dp_.AmbientColor = [0.55, 0.57, 0.62]
    # fixed camera framing the whole length (the sample moves to the left)
    cx, cy, cz = 3.3e-3, 0.5 * (b[2] + b[3]), 0.5 * (b[4] + b[5])
    cam = view.GetActiveCamera()
    cam.SetFocalPoint(cx, cy, cz)
    cam.SetPosition(cx + 2.0e-3, cy + 4.0e-3, cz + 14.0e-3)
    cam.SetViewUp(0, 1, 0)
    cam.SetViewAngle(30)
    view.CameraParallelProjection = 1
    view.CameraParallelScale = 0.45e-3
    SaveScreenshot("%s_%d.png" % (prefix, step), view, ImageResolution=[2400, 330], TransparentBackground=0)
    print("wrote", "%s_%d.png" % (prefix, step))
