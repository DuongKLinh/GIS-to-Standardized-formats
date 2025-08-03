import os
from qgis.core import QgsProject, QgsVectorFileWriter, QgsCoordinateReferenceSystem, QgsLayerTreeLayer, QgsReadWriteContext
from qgis.PyQt.QtXml import QDomDocument

# Đường dẫn tới thư mục lưu shapefiles, CSVs và QMDs (sử dụng raw string để tránh ký tự đặc biệt)
output_folder = r'Z:\BanDo\05_CSDL_huyen Giavien2\bando\GiaPhu\Dat_GiaPhu'

# Tạo thư mục con 'export' nếu chưa tồn tại
export_folder = os.path.join(output_folder, 'export')
if not os.path.exists(export_folder):
    os.makedirs(export_folder)

def get_unique_filename(output_folder, base_name, extension):
    """
    Hàm này trả về tên file duy nhất bằng cách thêm đuôi _2, _3... nếu tên file bị trùng.
    """
    count = 1
    output_path = os.path.join(output_folder, f"{base_name}.{extension}")
    
    while os.path.exists(output_path):
        count += 1
        output_path = os.path.join(output_folder, f"{base_name}_{count}.{extension}")
    
    return output_path

# Đặt CRS mục tiêu là EPSG:4326 - WGS 84
target_crs = QgsCoordinateReferenceSystem('EPSG:4326')

# Lấy danh sách tất cả các lớp đang mở
layers = QgsProject.instance().mapLayers().values()

for layer in layers:
    # Kiểm tra lớp có hợp lệ hay không
    if not layer.isValid():
        print(f"Layer {layer.name()} is invalid and will be skipped.")
        continue

    if layer.type() == layer.VectorLayer:  # Lớp vector
        # Lấy tên cơ bản của file
        base_name = layer.name()
        
        # Tạo tên file duy nhất cho shapefile
        shapefile_path = get_unique_filename(export_folder, base_name, "shp")
        
        # Tạo tên file duy nhất cho CSV
        csv_path = get_unique_filename(export_folder, base_name, "csv")
        
        # Tạo tên file duy nhất cho QMD
        qmd_path = get_unique_filename(export_folder, base_name, "qmd")
        
        # Xuất lớp ra shapefile với CRS EPSG:4326
        QgsVectorFileWriter.writeAsVectorFormat(layer, shapefile_path, "UTF-8", target_crs, driverName="ESRI Shapefile")
        
        # Xuất lớp ra CSV với CRS EPSG:4326
        QgsVectorFileWriter.writeAsVectorFormat(layer, csv_path, "UTF-8", target_crs, driverName="CSV")
        
        # Kiểm tra xem lớp có renderer (symbology) hay không
        renderer = layer.renderer()
        if renderer:
            # Trích xuất thông tin symbology (kiểu dáng, màu sắc)
            symbology_doc = QDomDocument()
            renderer.save(symbology_doc, QgsReadWriteContext())
            symbol_str = symbology_doc.toString()
        else:
            symbol_str = "No symbology information available"
        
        # Tạo và lưu metadata ra file .qmd bao gồm thông tin symbology
        metadata = layer.metadata()
        metadata_str = f"""
        <LayerMetadata>
            <Title>{metadata.title()}</Title>
            <Abstract>{metadata.abstract()}</Abstract>
            <Keywords>{','.join(metadata.keywords())}</Keywords>
            <Crs>{target_crs.authid()}</Crs>
            <Symbology>{symbol_str}</Symbology>
        </LayerMetadata>
        """
        
        with open(qmd_path, 'w', encoding='utf-8') as qmd_file:
            qmd_file.write(metadata_str.strip())

print("Export completed!")