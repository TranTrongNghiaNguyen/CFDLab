from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from cfdlab.cad.models.mass_properties import MassProperties

class OCCGeometryAnalyzer:

    def bounding_box(self, model):
        bbox = Bnd_Box()

        BRepBndLib.Add_s(
            model.geometry,
            bbox,
        )

        return bbox

    def bounds(self, model):
        bbox = self.bounding_box(model)

        bounds = bbox.Get()
        print(bounds)

        return bounds
    

    def volume(self, model):
        return self._volume_properties(model).Mass()
    

    def surface_area(self, model):
        props = GProp_GProps()

        BRepGProp.SurfaceProperties_s(
            model.geometry,
            props,
        )

        return props.Mass()
    

    def mass_properties(self, model):
        volume_props = self._volume_properties(model)
        surface_props = self._surface_properties(model)

        return MassProperties(
            volume=volume_props.Mass(),
            surface_area=surface_props.Mass(),
        )
    
    
    def _volume_properties(self, model):
        props = GProp_GProps()

        BRepGProp.VolumeProperties_s(
            model.geometry,
            props,
        )

        return props

    def _surface_properties(self, model):
        props = GProp_GProps()

        BRepGProp.SurfaceProperties_s(
            model.geometry,
            props,
        )

        return props