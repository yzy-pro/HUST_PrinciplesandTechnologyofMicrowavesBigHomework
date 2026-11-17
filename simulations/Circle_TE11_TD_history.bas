Sub Main()
' Required experiment model and solver settings
With Units
.Geometry "mm"
.Frequency "GHz"
.Time "ns"
End With
StoreParameter "R", "10"
StoreParameter "L", "40"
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
.OuterRadius "R"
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
.NumberOfModes "2"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "True"
.Xrange "-R", "R"
.Yrange "-R", "R"
.Zrange "0", "0"
.ReferencePlaneDistance "0"
.Create
End With
With Port
.Reset
.PortNumber "2"
.NumberOfModes "2"
.Coordinates "Free"
.Orientation "zmax"
.PortOnBound "True"
.Xrange "-R", "R"
.Yrange "-R", "R"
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
Solver.FrequencyRange "9.5", "10.5"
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
