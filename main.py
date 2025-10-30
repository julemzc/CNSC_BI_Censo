# 1. Instala las librerías necesarias (si no las tienes)
#pip install pandas numpy matplotlib seaborn openpyxl

# 2. Ejecuta el análisis
from censo_analysis import CensoAnalyzer

# Cargar y analizar
analyzer = CensoAnalyzer('/output/CensoAnalisis_250819_cg.xlsx')

# Ejecutar análisis completo
#analyzer.analisis_calidad_datos()
#analyzer.analisis_insights_descriptivos()
#analyzer.generar_reporte_ejecutivo()