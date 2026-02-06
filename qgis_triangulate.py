from qgis.core import ( QgsApplication, QgsDataSourceUri, QgsPointXY,
                        QgsProject, QgsFields, QgsFeature,
                        QgsGeometry, QgsPolygon, QgsFeature,
                        QgsMultiPoint, QgsMultiPolygon, QgsWkbTypes,
                        QgsVectorLayerUtils )

from qgis.core.additions.edit import edit
import qgis.core


# entry point for the Script Runner plugin
def run_script(iface):
    world_borders = QgsProject.instance().mapLayersByName('world-administrative-boundaries-countries')[0]
    us_states = QgsProject.instance().mapLayersByName('georef-united-states-of-america-state')[0]

    world_border_points = QgsProject.instance().mapLayersByName('BorderPoints')[0]
    us_border_points = QgsProject.instance().mapLayersByName('us_states_points')[0]
    mesh_layer = QgsProject.instance().mapLayersByName('country_mesh')[0]
    generate_points(world_borders, world_border_points, mesh_layer)
    generate_points(us_states, us_border_points, mesh_layer, us_states=True) 

    
def generate_points(source_layer, points_layer, mesh_layer, us_states=False):
    features = source_layer.getFeatures()
    
    for f_index in features:
        geom = f_index.geometry()
        attr = f_index.attributeMap()
        if geom.type() != QgsWkbTypes.PolygonGeometry:
            if geomSingleType:
                raise ValueError("Need to have multi polygon ")

        if not us_states:

            if attr['english_short'] == 'United States':
                # We're going to add the individual US states separately

                continue
        if geom.isMultipart():
            x = geom.asMultiPolygon()
        else:
            multi = QgsGeometry.fromMultiPolygonXY([geom.asPolygon()])
            x = multi.asMultiPolygon()

        

        added_features = []
        tri_added_features = []
        for poly_index in x:
            points = [p for p in poly_index]
            # I don't know why this is a nested list.  Maybe because poly_index is an iterator?
            # There is something funky going on.
            
            gPolygon = QgsGeometry.fromPolygonXY(points)
            #tri_geo = gPolygon.delaunayTriangulation()
            tri_geo = gPolygon.constrainedDelaunayTriangulation()
            tri_geo_list = list(tri_geo.asGeometryCollection())
                        
            multi_point = QgsMultiPoint(points[0]   )
            border_feature = QgsFeature(points_layer.fields())
            border_feature.setGeometry(multi_point)
            name = attr['english_short'] if not us_states else attr['ste_name'][0]
            print(f"Multi polygon for {name}")
            border_feature.setAttributes([None, name])

            added_features.append(border_feature)

            # I'm going to add a feature for every triangle in the
            # mesh.  This is pretty dumb, but I can't figure out how
            # to use a multipolygon for this.
            #
            # A mesh layer might be even better, but IDK.
            for tri_index in tri_geo_list:
                tri_feature = QgsFeature(mesh_layer.fields())
                tri_feature.setAttributes([None, name])
                tri_added_features.append(tri_feature)
                tri_feature.setGeometry(tri_index)
                tri_added_features.append(tri_feature)
                
        points_layer.dataProvider().addFeatures(added_features)
        mesh_layer.dataProvider().addFeatures(tri_added_features)
            
