from qgis.core import ( QgsApplication, QgsDataSourceUri,
                        QgsCategorizedSymbolRenderer, QgsClassificationRange, QgsPointXY,
                        QgsProject, QgsExpression, QgsField, QgsFields, QgsFeature,
                        QgsGeometry, QgsFeature, QgsMultiPoint,
                        QgsGraduatedSymbolRenderer, QgsMarkerSymbol, QgsMessageLog,
                        QgsRectangle, QgsRendererCategory, QgsRendererRange, QgsSymbol,
                        QgsVectorDataProvider, QgsVectorLayer, QgsVectorFileWriter,
                        QgsWkbTypes, QgsSpatialIndex, QgsVectorLayerUtils )

from qgis.core.additions.edit import edit

from qgis.PyQt.QtGui import QColor

# entry point for the Script Runner plugin
def run_script(iface):
    world_borders = QgsProject.instance().mapLayersByName('world-administrative-boundaries-countries')[0]
    us_states = QgsProject.instance().mapLayersByName('georef-united-states-of-america-state')[0]

    world_border_points = QgsProject.instance().mapLayersByName('BorderPoints')[0]
    generate_points(world_borders, world_border_points)


def generate_points(source_layer, points_layer, mesh_layer):
    features = source_layer.getFeatures()
    for f_index in features:
        geom = f_index.geometry()
        attr = f_index.attributeMap()
        if geom.type() != QgsWkbTypes.PolygonGeometry:
            if geomSingleType:
                raise ValueError("Need to have multi polygon ")
        x = geom.asMultiPolygon()
        
        print(f"Multi polygon for {attr['english_short']}")
        added_features = []
        for poly_index in x:
            points = [p for p in poly_index]
            # I don't know why this is a nested list.  Maybe becae poly_index is an iterator?
            # There is something funky going on.
            points = points[0]
            
            multi_point = QgsMultiPoint(points   )
            border_feature = QgsFeature(points_layer.fields())
            border_feature.setGeometry(multi_point)
            border_feature.setAttributes([None, attr['english_short']])

            pk_field_index = points_layer.fields().indexFromName("pkuid")

            border_feature[pk_field_index] = None

            added_features.append(border_feature)
            mesh = 
        points_layer.dataProvider().addFeatures(added_features)
                
            
