Sub Main()
' Required experiment model and solver settings
With Units
.Geometry "mm"
.Frequency "GHz"
.Time "ns"
End With
StoreParameter "a", "22.86"
StoreParameter "b", "10.16"
StoreParameter "L", "60"
ChangeSolverType "HF Time Domain"
With Background
.Reset
.Type "pec"
.XminSpace "0"
.XmaxSpace "0"
.YminSpace "0"
.YmaxSpace "0"
.ZminSpace "0"
.ZmaxSpace "0"
End With
With Boundary
.Xmin "electric"
.Xmax "electric"
.Ymin "electric"
.Ymax "electric"
.Zmin "electric"
.Zmax "electric"
End With
Component.New "guide"
With Brick
.Reset
.Name "vacuum"
.Component "guide"
.Material "Vacuum"
.Xrange "0", "a"
.Yrange "0", "b"
.Zrange "0", "L"
.Create
End With
With Port
.Reset
.PortNumber "1"
.NumberOfModes "1"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "True"
.Xrange "0", "a"
.Yrange "0", "b"
.Zrange "0", "0"
.ReferencePlaneDistance "0"
.Create
End With
With Port
.Reset
.PortNumber "2"
.NumberOfModes "1"
.Coordinates "Free"
.Orientation "zmax"
.PortOnBound "True"
.Xrange "0", "a"
.Yrange "0", "b"
.Zrange "L", "L"
.ReferencePlaneDistance "0"
.Create
End With
With Monitor
.Reset
.Name "e-field (f=10)"
.Domain "Frequency"
.FieldType "Efield"
.Frequency "10"
.UseSubvolume "False"
.Create
End With
With Monitor
.Reset
.Name "h-field (f=10)"
.Domain "Frequency"
.FieldType "Hfield"
.Frequency "10"
.UseSubvolume "False"
.Create
End With
Solver.FrequencyRange "8", "12"
Mesh.MeshType "PBA"
Mesh.LinesPerWavelength "30"
Mesh.MinimumStepNumber "30"
With Solver
.StimulationPort "1"
.StimulationMode "1"
.SteadyStateLimit "-40"
.CalculateModesOnly "False"
.AutoNormImpedance "False"
End With

' Refine wavelength and model size mesh limits
With MeshSettings
.SetMeshType "Hex"
.Set "StepsPerWaveNear", "30"
.Set "StepsPerBoxNear", "30"
End With
Solver.StimulationPort "1"
Solver.StimulationMode "1"

End Sub
