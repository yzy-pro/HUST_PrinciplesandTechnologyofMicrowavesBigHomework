Sub Main()
' Required experiment model and solver settings
With Units
.Geometry "mm"
.Frequency "GHz"
.Time "ns"
End With
StoreParameter "ri", "1"
StoreParameter "ro", "2.3"
StoreParameter "L", "30"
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
With Cylinder
.Reset
.Name "vacuum"
.Component "guide"
.Material "Vacuum"
.Axis "z"
.OuterRadius "ro"
.InnerRadius "ri"
.Xcenter "0"
.Ycenter "0"
.Zrange "0", "L"
.Segments "0"
.Create
End With
With Cylinder
.Reset
.Name "inner_conductor"
.Component "guide"
.Material "PEC"
.Axis "z"
.OuterRadius "ri"
.InnerRadius "0"
.Xcenter "0"
.Ycenter "0"
.Zrange "0", "L"
.Segments "0"
.Create
End With
With Port
.Reset
.PortNumber "1"
.NumberOfModes "1"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "True"
.Xrange "-ro", "ro"
.Yrange "-ro", "ro"
.Zrange "0", "0"
.ReferencePlaneDistance "0"
.PortImpedanceAndCalibration "True"
.AddModeLineByPoint "1", "ri", "0", "0", "ro", "0", "0", "False"
.AddModeLine "1", "1", "1", "1"
.Create
End With
With Port
.Reset
.PortNumber "2"
.NumberOfModes "1"
.Coordinates "Free"
.Orientation "zmax"
.PortOnBound "True"
.Xrange "-ro", "ro"
.Yrange "-ro", "ro"
.Zrange "L", "L"
.ReferencePlaneDistance "0"
.PortImpedanceAndCalibration "True"
.AddModeLineByPoint "1", "ri", "0", "L", "ro", "0", "L", "False"
.AddModeLine "1", "1", "1", "1"
.Create
End With
With Monitor
.Reset
.Name "e-field (f=3)"
.Domain "Frequency"
.FieldType "Efield"
.Frequency "3"
.UseSubvolume "False"
.Create
End With
With Monitor
.Reset
.Name "h-field (f=3)"
.Domain "Frequency"
.FieldType "Hfield"
.Frequency "3"
.UseSubvolume "False"
.Create
End With
Solver.FrequencyRange "1", "5"
Mesh.MeshType "PBA"
With MeshSettings
.SetMeshType "Hex"
.Set "StepsPerWaveNear", "30"
End With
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
.Set "StepsPerBoxNear", "240"
End With
Solver.StimulationPort "1"
Solver.StimulationMode "1"

End Sub
