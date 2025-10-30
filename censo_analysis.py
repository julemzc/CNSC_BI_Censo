"""
ANÁLISIS COMPLETO: CENSO GUBERNAMENTAL COLOMBIANO
Opción 1: Análisis de Calidad de Datos
Opción 2: Insights Descriptivos con Visualización

Autor: Análisis para 130,000 registros
Fecha: Octubre 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')
pd.options.display.max_columns = None


# Configuración de visualización
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (15, 8)
plt.rcParams['font.size'] = 10

class CensoAnalyzer:
    #Analizador completo para datos del Censo
    
    def __init__(self, filepath):
        #Inicializar y cargar datos
        print(" Cargando datos...")
#        self.df = pd.read_csv(filepath, sep='|', encoding='utf-8')
        self.df = pd.read_excel(filepath)
        print(f" Datos cargados: {len(self.df):,} registros")
        self._prepare_data()

    def _prepare_data(self):
        
        #Preparar y limpiar datos
        print(" Preparando datos...")
        
        # Convertir fechas
        date_cols = ['fcd fecha nacimiento', 'fecha radicado', 'fecha anotacion']
        for col in date_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
        
        # Crear categorías de calificación
        calificacion_map = {
            '1.Idéntico': 'Idéntico',
            '2.Coincide': 'Coincide', 
            '3.Revisar': 'Revisar',
            '4.Dudoso': 'Dudoso',
            '5.NO coincide': 'NO coincide'
        }
        
        # Aplicar mapeo a columnas de calificación
        calif_cols = [col for col in self.df.columns if 'calf' in col.lower()]
        for col in calif_cols:
            if col in self.df.columns:
                self.df[f'{col}_cat'] = self.df[col].astype(str).map(calificacion_map)
        
        print(" Datos preparados")

    def analisis_calidad_datos(self):
        #OPCIÓN 1: Análisis completo de calidad de datos
        print("\n" + "="*80)
        print(" OPCIÓN 1: ANÁLISIS DE CALIDAD DE DATOS")
        print("="*80)
        
        # 1. Resumen general de coincidencias
        self._resumen_coincidencias()
        
        # 2. Análisis de discrepancias por campo
        self._analisis_discrepancias()
        
        # 3. Matriz de similitud
        self._matriz_similitud()
        
        # 4. Detección de anomalías
        self._deteccion_anomalias()
        
        # 5. Casos críticos
        self._identificar_casos_criticos()
    
    def _resumen_coincidencias(self):
        #Resumen de coincidencias entre Censo y RPCA
        print("\n 1. RESUMEN DE COINCIDENCIAS CENSO-RPCA")
        print("-" * 80)
        
        # Registros con y sin RPCA
        tiene_rpca = self.df['rpca fuente'].notna().sum()
        sin_rpca = self.df['rpca fuente'].isna().sum()
        
        print(f"\n✓ Registros con match en RPCA: {tiene_rpca:,} ({tiene_rpca/len(self.df)*100:.1f}%)")
        print(f"✗ Registros SIN match en RPCA: {sin_rpca:,} ({sin_rpca/len(self.df)*100:.1f}%)")
        
        # Análisis de calificación persona
        if 'calf persona censo fcd' in self.df.columns:
            calif_persona = self.df['calf persona censo fcd'].value_counts()
            print(f"\n Calificación de Persona:")
            for val, count in calif_persona.items():
                pct = count/len(self.df)*100
                print(f"   {val}: {count:,} ({pct:.1f}%)")
        
        # Visualización
        self._plot_resumen_coincidencias(tiene_rpca, sin_rpca)
    
    def _plot_resumen_coincidencias(self, tiene_rpca, sin_rpca):
        #Gráfico de resumen de coincidencias
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        # Gráfico 1: Pie chart de match RPCA
        axes[0].pie([tiene_rpca, sin_rpca], 
                    labels=['Con RPCA', 'Sin RPCA'],
                    autopct='%1.1f%%',
                    colors=['#2ecc71', '#e74c3c'],
                    startangle=90)
        axes[0].set_title('Cobertura de Registros en RPCA', fontsize=14, fontweight='bold')
        
        # Gráfico 2: Calificaciones por campo
        calif_cols = [col for col in self.df.columns if 'calf' in col.lower() and col.endswith('_cat')]
        print('calif_df'+str(calif_df.shape))
        if calif_cols:
            calif_data = []
            for col in calif_cols[:5]:  # Top 5 campos
                counts = self.df[col].value_counts()
                calif_data.append(counts)
            
            if calif_data:
                calif_df = pd.DataFrame(calif_data).T.fillna(0)
                calif_df.plot(kind='bar', ax=axes[1], stacked=True)
                axes[1].set_title('Distribución de Calificaciones por Campo', fontsize=14, fontweight='bold')
                axes[1].set_xlabel('Calificación')
                axes[1].set_ylabel('Cantidad de Registros')
                axes[1].legend(title='Campo', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
                axes[1].tick_params(axis='x', rotation=45)
        
        # Gráfico 3: Similitud promedio por campo
        simil_cols = [col for col in self.df.columns if 'simil' in col.lower()]
        if simil_cols:
            simil_means = []
            simil_names = []
            for col in simil_cols[:8]:  # Top 8 campos
                mean_val = pd.to_numeric(self.df[col], errors='coerce').mean()
                if not pd.isna(mean_val):
                    simil_means.append(mean_val)
                    simil_names.append(col.replace('simil', '').replace('censo rpca', '').strip())
            
            if simil_means:
                axes[2].barh(simil_names, simil_means, color=plt.cm.RdYlGn(np.array(simil_means)/100))
                axes[2].set_xlabel('Similitud Promedio (%)')
                axes[2].set_title('Similitud Promedio por Campo', fontsize=14, fontweight='bold')
                axes[2].axvline(x=80, color='red', linestyle='--', alpha=0.5, label='Umbral 80%')
                axes[2].legend()
        
        plt.tight_layout()
        plt.savefig('01_resumen_coincidencias.png', dpi=300, bbox_inches='tight')
        print("\n Gráfico guardado: 01_resumen_coincidencias.png")
        plt.close()
    
    def _analisis_discrepancias(self):
        #Análisis detallado de discrepancias
        print("\n 2. ANÁLISIS DE DISCREPANCIAS")
        print("-" * 80)
        
        # Identificar registros con problemas
        calif_cols = [col for col in self.df.columns if 'calf' in col.lower() and not col.endswith('_cat')]
        
        problemas = {}
        for col in calif_cols:
            if col in self.df.columns:
                # Contar NO coincide y Dudoso
                vals = self.df[col].astype(str)
                prob_count = vals.str.contains('5.NO coincide|4.Dudoso', na=False).sum()
                if prob_count > 0:
                    problemas[col] = prob_count
        
        if problemas:
            print("\n Campos con más discrepancias:")
            sorted_prob = sorted(problemas.items(), key=lambda x: x[1], reverse=True)
            for campo, count in sorted_prob[:10]:
                pct = count/len(self.df)*100
                print(f"   {campo}: {count:,} ({pct:.1f}%)")
            
            # Visualizar
            self._plot_discrepancias(sorted_prob[:10])
    
    def _plot_discrepancias(self, problemas):
        # Gráfico de discrepancias
        campos = [p[0].replace('calf ', '').replace(' censo rpca', '') for p in problemas]
        valores = [p[1] for p in problemas]
        
        plt.figure(figsize=(12, 8))
        plt.barh(campos, valores, color='#e74c3c')
        plt.xlabel('Número de Discrepancias')
        plt.title('Top 10 Campos con Más Discrepancias', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig('02_discrepancias.png', dpi=300, bbox_inches='tight')
        print("\n Gráfico guardado: 02_discrepancias.png")
        plt.close()
    
    def _matriz_similitud(self):
        # Matriz de correlación de similitudes
        print("\n 3. MATRIZ DE SIMILITUD ENTRE CAMPOS")
        print("-" * 80)
        
        simil_cols = [col for col in self.df.columns if 'simil' in col.lower()]
        if len(simil_cols) > 1:
            simil_data = self.df[simil_cols].apply(pd.to_numeric, errors='coerce')
            
            # Calcular correlación
            corr_matrix = simil_data.corr()
            
            # Visualizar
            plt.figure(figsize=(14, 12))
            mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
            sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', 
                       cmap='RdYlGn', center=0.5, square=True,
                       linewidths=0.5, cbar_kws={"shrink": 0.8})
            plt.title('Matriz de Correlación de Similitudes entre Campos', 
                     fontsize=16, fontweight='bold')
            plt.tight_layout()
            plt.savefig('03_matriz_similitud.png', dpi=300, bbox_inches='tight')
            print("\n Gráfico guardado: 03_matriz_similitud.png")
            plt.close()
            
            # Estadísticas
            print("\n Estadísticas de Similitud:")
            print(simil_data.describe().round(2))
    
    def _deteccion_anomalias(self):
        #Detectar anomalías en los datos
        print("\n 4. DETECCIÓN DE ANOMALÍAS")
        print("-" * 80)
        
        anomalias = []
        
        # Anomalía 1: Edad vs Cargo
        if 'fcd edad' in self.df.columns and 'censo nivel' in self.df.columns:
            # Profesionales muy jóvenes (< 20 años)
            prof_jovenes = self.df[(self.df['censo nivel'] == 'Profesional') & 
                                   (self.df['fcd edad'] < 20)]
            if len(prof_jovenes) > 0:
                anomalias.append(f"⚠️ {len(prof_jovenes)} profesionales menores de 20 años")
            
            # Asistenciales mayores de 60
            asis_mayores = self.df[(self.df['censo nivel'] == 'Asistencial') & 
                                   (self.df['fcd edad'] > 60)]
            if len(asis_mayores) > 0:
                anomalias.append(f"⚠️ {len(asis_mayores)} asistenciales mayores de 60 años")
        
        # Anomalía 2: Coincidencia perfecta pero similitud baja
        if 'calf persona censo fcd' in self.df.columns and 'simil persona censo fcd' in self.df.columns:
            inconsistentes = self.df[
                (self.df['calf persona censo fcd'] == 1) & 
                (pd.to_numeric(self.df['simil persona censo fcd'], errors='coerce') < 80)
            ]
            if len(inconsistentes) > 0:
                anomalias.append(f" {len(inconsistentes)} registros con calificación perfecta pero similitud <80%")
        
        # Anomalía 3: Documentos duplicados
        if 'fcd persona id' in self.df.columns:
            duplicados = self.df['fcd persona id'].duplicated().sum()
            if duplicados > 0:
                anomalias.append(f" {duplicados} documentos duplicados")
        
        if anomalias:
            print("\n Anomalías Detectadas:")
            for anom in anomalias:
                print(f"   {anom}")
        else:
            print("\n No se detectaron anomalías significativas")
    
    def _identificar_casos_criticos(self):
        #Identificar casos que requieren revisión urgente
        print("\n 5. CASOS CRÍTICOS PARA REVISIÓN")
        print("-" * 80)
        
        # Criterios de criticidad
        criticos = self.df[
            (self.df['calf persona censo fcd'].astype(str).str.contains('5.NO coincide|4.Dudoso', na=False)) |
            (self.df['calf entidad  censo rpca'].astype(str).str.contains('5.NO coincide', na=False))
        ].copy()
        
        print(f"\n Total de casos críticos: {len(criticos):,} ({len(criticos)/len(self.df)*100:.1f}%)")
        
        if len(criticos) > 0:
            # Exportar casos críticos
            criticos_export = criticos[[
                'fcd persona id', 'censo entidad', 'censo departamento',
                'censo denominacion', 'censo nivel', 'fcd edad',
                'calf persona censo fcd', 'calf entidad  censo rpca'
            ]].copy()
            
            criticos_export.to_excel('casos_criticos.xlsx', index=False)
            print(" Casos críticos exportados: casos_criticos.xlsx")
            
            # Top departamentos con casos críticos
            if 'censo departamento' in criticos.columns:
                top_depts = criticos['censo departamento'].value_counts().head(10)
                print("\n Top 10 Departamentos con Casos Críticos:")
                for dept, count in top_depts.items():
                    print(f"   {dept}: {count:,}")
    
"""
    def analisis_insights_descriptivos(self):
        #OPCIÓN 2: Insights descriptivos con visualización
        print("\n" + "="*80)
        print(" OPCIÓN 2: INSIGHTS DESCRIPTIVOS")
        print("="*80)
        
        # 1. Distribución demográfica
        self._analisis_demografico()
        
        # 2. Análisis geográfico
        self._analisis_geografico()
        
        # 3. Análisis temporal
        self._analisis_temporal()
        
        # 4. Análisis por entidad
        self._analisis_entidades()
    
    def _analisis_demografico(self):
        #Análisis demográfico completo
        print("\n 1. ANÁLISIS DEMOGRÁFICO")
        print("-" * 80)
        
        fig, axes = plt.subplots(2, 2, figsize=(18, 14))
        
        # Gráfico 1: Distribución de edades
        if 'fcd edad' in self.df.columns:
            reporte.append(f"\nEdad promedio: {self.df['fcd edad'].mean():.1f} años")
            reporte.append(f"Edad mediana: {self.df['fcd edad'].median():.1f} años")
            reporte.append(f"Rango de edad: {self.df['fcd edad'].min():.0f} - {self.df['fcd edad'].max():.0f} años")
        
        if 'fcd genero' in self.df.columns:
            genero_counts = self.df['fcd genero'].value_counts()
            reporte.append(f"\nDistribución de género:")
            for gen, count in genero_counts.items():
                reporte.append(f"  - {gen}: {count:,} ({count/len(self.df)*100:.1f}%)")
        
        # Sección 3: Geografía
        reporte.append("\n\n" + "="*80)
        reporte.append("3. DISTRIBUCIÓN GEOGRÁFICA")
        reporte.append("="*80)
        
        if 'censo departamento' in self.df.columns:
            top_depts = self.df['censo departamento'].value_counts().head(5)
            reporte.append(f"\nTop 5 departamentos:")
            for i, (dept, count) in enumerate(top_depts.items(), 1):
                reporte.append(f"  {i}. {dept}: {count:,} ({count/len(self.df)*100:.1f}%)")
        
        # Sección 4: Recomendaciones
        reporte.append("\n\n" + "="*80)
        reporte.append("4. RECOMENDACIONES CLAVE")
        reporte.append("="*80)
        
        reporte.append("\n✓ ACCIONES PRIORITARIAS:")
        reporte.append("  1. Revisar casos críticos exportados (casos_criticos.xlsx)")
        reporte.append("  2. Validar campos con similitud < 80%")
        reporte.append("  3. Completar registros sin match en RPCA")
        reporte.append("  4. Investigar anomalías detectadas en edades/cargos")
        
        # Guardar reporte
        reporte_text = '\n'.join(reporte)
        with open('reporte_ejecutivo.txt', 'w', encoding='utf-8') as f:
            f.write(reporte_text)
        
        print("\n Reporte ejecutivo guardado: reporte_ejecutivo.txt")
        print("\n" + reporte_text)
    
    def ejecutar_analisis_completo(self):
        #Ejecutar todo el análisis de una vez
        print("\n🚀 INICIANDO ANÁLISIS COMPLETO")
        print("="*80)
        
        self.analisis_calidad_datos()
        self.analisis_insights_descriptivos()
        self.generar_reporte_ejecutivo()
        
        print("\n\n" + "="*80)
        print(" ANÁLISIS COMPLETADO")
        print("="*80)
        print("\n Archivos generados:")
        print("   • 01_resumen_coincidencias.png")
        print("   • 02_discrepancias.png")
        print("   • 03_matriz_similitud.png")
        print("   • 04_analisis_demografico.png")
        print("   • 05_analisis_geografico.png")
        print("   • 06_analisis_temporal.png")
        print("   • 07_analisis_entidades.png")
        print("   • casos_criticos.xlsx")
        print("   • reporte_ejecutivo.txt")
        print("\n ¡Listo para presentar a tu jefe!")


# EJECUCIÓN PRINCIPAL
if __name__ == "__main__":
    import sys
    
    print('
    ╔═══════════════════════════════════════════════════════════╗
    ║   ANÁLISIS COMPLETO - CENSO GUBERNAMENTAL COLOMBIANO     ║
    ║   Calidad de Datos + Insights Descriptivos               ║
    ╚═══════════════════════════════════════════════════════════╝
    ')
    
    # Verificar que se proporcionó el archivo
    if len(sys.argv) < 2:
        print("\n ERROR: Debes proporcionar el archivo CSV")
        print("\n Uso:")
        print("   python censo_analysis.py tu_archivo.csv")
        print("\nEjemplo:")
        print("   python censo_analysis.py datos_censo.csv")
        sys.exit(1)
    
    archivo = sys.argv[1]
    
    try:
        # Crear analizador y ejecutar
        analyzer = CensoAnalyzer(archivo)
        analyzer.ejecutar_analisis_completo()
        
    except FileNotFoundError:
        print(f"\n ERROR: No se encontró el archivo '{archivo}'")
        print("Verifica que el archivo existe y la ruta es correcta.")
    except Exception as e:
        print(f"\n ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
            axes[0, 0].hist(self.df['fcd edad'].dropna(), bins=50, color='#3498db', edgecolor='black')
            axes[0, 0].set_xlabel('Edad')
            axes[0, 0].set_ylabel('Frecuencia')
            axes[0, 0].set_title('Distribución de Edades', fontsize=14, fontweight='bold')
            axes[0, 0].axvline(self.df['fcd edad'].median(), color='red', 
                              linestyle='--', label=f"Mediana: {self.df['fcd edad'].median():.0f}")
            axes[0, 0].legend()
            
            print(f"\n Estadísticas de Edad:")
            print(f"   Edad promedio: {self.df['fcd edad'].mean():.1f} años")
            print(f"   Edad mediana: {self.df['fcd edad'].median():.1f} años")
            print(f"   Rango: {self.df['fcd edad'].min():.0f} - {self.df['fcd edad'].max():.0f} años")
        
        # Gráfico 2: Distribución por género
        if 'fcd genero' in self.df.columns:
            genero_counts = self.df['fcd genero'].value_counts()
            axes[0, 1].pie(genero_counts, labels=genero_counts.index, autopct='%1.1f%%',
                          colors=['#3498db', '#e91e63'], startangle=90)
            axes[0, 1].set_title('Distribución por Género', fontsize=14, fontweight='bold')
            
            print(f"\n⚥ Distribución de Género:")
            for gen, count in genero_counts.items():
                print(f"   {gen}: {count:,} ({count/len(self.df)*100:.1f}%)")
        
        # Gráfico 3: Edad por nivel
        if 'fcd edad' in self.df.columns and 'censo nivel' in self.df.columns:
            nivel_edad = self.df.groupby('censo nivel')['fcd edad'].apply(list)
            axes[1, 0].boxplot([nivel_edad[nivel] for nivel in nivel_edad.index if len(nivel_edad[nivel]) > 0],
                              labels=nivel_edad.index)
            axes[1, 0].set_ylabel('Edad')
            axes[1, 0].set_title('Distribución de Edad por Nivel', fontsize=14, fontweight='bold')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Gráfico 4: Género por nivel
        if 'fcd genero' in self.df.columns and 'censo nivel' in self.df.columns:
            genero_nivel = pd.crosstab(self.df['censo nivel'], self.df['fcd genero'])
            genero_nivel.plot(kind='bar', ax=axes[1, 1], stacked=False, color=['#3498db', '#e91e63'])
            axes[1, 1].set_xlabel('Nivel')
            axes[1, 1].set_ylabel('Cantidad')
            axes[1, 1].set_title('Distribución de Género por Nivel', fontsize=14, fontweight='bold')
            axes[1, 1].legend(title='Género')
            axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('04_analisis_demografico.png', dpi=300, bbox_inches='tight')
        print("\n Gráfico guardado: 04_analisis_demografico.png")
        plt.close()
    
    def _analisis_geografico(self):
        # Análisis geográfico
        print("\n 2. ANÁLISIS GEOGRÁFICO")
        print("-" * 80)
        
        fig, axes = plt.subplots(1, 2, figsize=(18, 8))
        
        # Top departamentos
        if 'censo departamento' in self.df.columns:
            top_depts = self.df['censo departamento'].value_counts().head(15)
            axes[0].barh(range(len(top_depts)), top_depts.values, color='#2ecc71')
            axes[0].set_yticks(range(len(top_depts)))
            axes[0].set_yticklabels(top_depts.index)
            axes[0].set_xlabel('Cantidad de Registros')
            axes[0].set_title('Top 15 Departamentos', fontsize=14, fontweight='bold')
            axes[0].invert_yaxis()
            
            print(f"\n Top 10 Departamentos:")
            for i, (dept, count) in enumerate(top_depts.head(10).items(), 1):
                print(f"   {i}. {dept}: {count:,} ({count/len(self.df)*100:.1f}%)")
        
        # Distribución por tipo de entidad
        if 'censo tipo entidad' in self.df.columns:
            tipo_counts = self.df['censo tipo entidad'].value_counts()
            axes[1].pie(tipo_counts, labels=tipo_counts.index, autopct='%1.1f%%',
                       startangle=90)
            axes[1].set_title('Distribución por Tipo de Entidad', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('05_analisis_geografico.png', dpi=300, bbox_inches='tight')
        print("\n Gráfico guardado: 05_analisis_geografico.png")
        plt.close()
    
    def _analisis_temporal(self):
        #Análisis temporal
        print("\n 3. ANÁLISIS TEMPORAL")
        print("-" * 80)
        
        if 'fecha radicado' in self.df.columns:
            df_temp = self.df[self.df['fecha radicado'].notna()].copy()
            
            if len(df_temp) > 0:
                # Tendencia mensual
                df_temp['mes_radicado'] = df_temp['fecha radicado'].dt.to_period('M')
                radicados_mes = df_temp['mes_radicado'].value_counts().sort_index()
                
                plt.figure(figsize=(16, 6))
                radicados_mes.plot(kind='line', marker='o', linewidth=2, markersize=8)
                plt.xlabel('Mes')
                plt.ylabel('Cantidad de Radicaciones')
                plt.title('Tendencia de Radicaciones por Mes', fontsize=16, fontweight='bold')
                plt.grid(True, alpha=0.3)
                plt.xticks(rotation=45)
                plt.tight_layout()
                plt.savefig('06_analisis_temporal.png', dpi=300, bbox_inches='tight')
                print("\n Gráfico guardado: 06_analisis_temporal.png")
                plt.close()
                
                print(f"\n Período de radicaciones:")
                print(f"  Desde: {df_temp['fecha radicado'].min()}")
                print(f"  Hasta: {df_temp['fecha radicado'].max()}")
                print(f"  Promedio mensual: {radicados_mes.mean():.0f} radicaciones")
    
    def _analisis_entidades(self):
        # Análisis por entidades
        print("\n 4. ANÁLISIS POR ENTIDADES")
        print("-" * 80)
        
        fig, axes = plt.subplots(2, 2, figsize=(18, 14))
        
        # Top entidades
        if 'censo entidad' in self.df.columns:
            top_ent = self.df['censo entidad'].value_counts().head(15)
            axes[0, 0].barh(range(len(top_ent)), top_ent.values, color='#9b59b6')
            axes[0, 0].set_yticks(range(len(top_ent)))
            axes[0, 0].set_yticklabels([e[:40] + '...' if len(e) > 40 else e for e in top_ent.index], fontsize=8)
            axes[0, 0].set_xlabel('Cantidad de Registros')
            axes[0, 0].set_title('Top 15 Entidades', fontsize=14, fontweight='bold')
            axes[0, 0].invert_yaxis()
            
            print(f"\n Top 10 Entidades:")
            for i, (ent, count) in enumerate(top_ent.head(10).items(), 1):
                print(f"   {i}. {ent}: {count:,}")
        
        # Distribución por nivel
        if 'censo nivel' in self.df.columns:
            nivel_counts = self.df['censo nivel'].value_counts()
            axes[0, 1].pie(nivel_counts, labels=nivel_counts.index, autopct='%1.1f%%',
                          colors=plt.cm.Set3(range(len(nivel_counts))), startangle=90)
            axes[0, 1].set_title('Distribución por Nivel', fontsize=14, fontweight='bold')
            
            print(f"\n Distribución por Nivel:")
            for nivel, count in nivel_counts.items():
                print(f"   {nivel}: {count:,} ({count/len(self.df)*100:.1f}%)")
        
        # Top denominaciones
        if 'censo denominacion' in self.df.columns:
            top_denom = self.df['censo denominacion'].value_counts().head(15)
            axes[1, 0].barh(range(len(top_denom)), top_denom.values, color='#e67e22')
            axes[1, 0].set_yticks(range(len(top_denom)))
            axes[1, 0].set_yticklabels(top_denom.index, fontsize=8)
            axes[1, 0].set_xlabel('Cantidad')
            axes[1, 0].set_title('Top 15 Denominaciones', fontsize=14, fontweight='bold')
            axes[1, 0].invert_yaxis()
        
        # Edad promedio por nivel
        if 'fcd edad' in self.df.columns and 'censo nivel' in self.df.columns:
            edad_nivel = self.df.groupby('censo nivel')['fcd edad'].mean().sort_values(ascending=False)
            axes[1, 1].bar(range(len(edad_nivel)), edad_nivel.values, 
                          color=plt.cm.viridis(edad_nivel.values/edad_nivel.max()))
            axes[1, 1].set_xticks(range(len(edad_nivel)))
            axes[1, 1].set_xticklabels(edad_nivel.index, rotation=45, ha='right')
            axes[1, 1].set_ylabel('Edad Promedio')
            axes[1, 1].set_title('Edad Promedio por Nivel', fontsize=14, fontweight='bold')
            
            # Agregar valores en las barras
            for i, v in enumerate(edad_nivel.values):
                axes[1, 1].text(i, v + 0.5, f'{v:.1f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('07_analisis_entidades.png', dpi=300, bbox_inches='tight')
        print("\n Gráfico guardado: 07_analisis_entidades.png")
        plt.close()
    
    def generar_reporte_ejecutivo(self):
        # Generar reporte ejecutivo en texto
        print("\n" + "="*80)
        print(" GENERANDO REPORTE EJECUTIVO")
        print("="*80)
        
        reporte = []
        reporte.append("="*80)
        reporte.append("     REPORTE EJECUTIVO - ANÁLISIS CENSO GUBERNAMENTAL")
        reporte.append("="*80)
        reporte.append(f"\nFecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        reporte.append(f"Total de registros analizados: {len(self.df):,}")
        reporte.append(f"Período de análisis: Censo 2024-2025")
        
        # RESUMEN EJECUTIVO
        reporte.append("\n\n" + "="*80)
        reporte.append("RESUMEN EJECUTIVO")
        reporte.append("="*80)
        
        tiene_rpca = self.df['rpca fuente'].notna().sum()
        sin_rpca = self.df['rpca fuente'].isna().sum()
        
        reporte.append(f"\n• Total de servidores públicos: {len(self.df):,}")
        reporte.append(f"• Registros con match en RPCA: {tiene_rpca:,} ({tiene_rpca/len(self.df)*100:.1f}%)")
        reporte.append(f"• Registros pendientes de validación: {sin_rpca:,} ({sin_rpca/len(self.df)*100:.1f}%)")
        
        # Calcular casos críticos
        calif_cols = [col for col in self.df.columns if 'calf' in col.lower()]
        criticos_total = 0
        for col in calif_cols:
            criticos_total += self.df[col].astype(str).str.contains('5.NO coincide|4.Dudoso', na=False).sum()
        
        if criticos_total > 0:
            reporte.append(f"• Casos que requieren revisión: {criticos_total:,}")
        
        # Sección 1: Calidad de Datos
        reporte.append("\n\n" + "="*80)
        reporte.append("1. ANÁLISIS DE CALIDAD DE DATOS")
        reporte.append("="*80)
        
        reporte.append(f"\n1.1 COBERTURA DE REGISTROS")
        reporte.append(f"    ✓ Con match RPCA: {tiene_rpca:,} ({tiene_rpca/len(self.df)*100:.1f}%)")
        reporte.append(f"    ✗ Sin match RPCA: {sin_rpca:,} ({sin_rpca/len(self.df)*100:.1f}%)")
        
        # Análisis de calificación persona
        if 'calf persona censo fcd' in self.df.columns:
            reporte.append(f"\n1.2 CALIFICACIÓN DE COINCIDENCIA PERSONAL")
            calif_persona = self.df['calf persona censo fcd'].value_counts()
            for val in sorted(calif_persona.index):
                count = calif_persona[val]
                pct = count/len(self.df)*100
                reporte.append(f"    • {val}: {count:,} ({pct:.1f}%)")
        
        # Similitud promedio por campo
        simil_cols = [col for col in self.df.columns if 'simil' in col.lower()]
        if simil_cols:
            reporte.append(f"\n1.3 SIMILITUD PROMEDIO POR CAMPO")
            for col in simil_cols[:8]:
                mean_val = pd.to_numeric(self.df[col], errors='coerce').mean()
                if not pd.isna(mean_val):
                    status = "✓" if mean_val >= 80 else "x"
                    campo_name = col.replace('simil', '').replace('censo rpca', '').strip()
                    reporte.append(f"    {status} {campo_name}: {mean_val:.1f}%")
        
        # Identificar campos problemáticos
        calif_cols = [col for col in self.df.columns if 'calf' in col.lower() and not col.endswith('_cat')]
        problemas = {}
        for col in calif_cols:
            if col in self.df.columns:
                vals = self.df[col].astype(str)
                prob_count = vals.str.contains('5.NO coincide|4.Dudoso', na=False).sum()
                if prob_count > 0:
                    problemas[col] = prob_count
        
        if problemas:
            reporte.append(f"\n1.4 CAMPOS CON MÁS DISCREPANCIAS")
            sorted_prob = sorted(problemas.items(), key=lambda x: x[1], reverse=True)
            for campo, count in sorted_prob[:5]:
                pct = count/len(self.df)*100
                campo_name = campo.replace('calf', '').replace('censo rpca', '').strip()
                reporte.append(f"    {campo_name}: {count:,} ({pct:.1f}%)")
        
        # Sección 2: Demografía
        reporte.append("\n\n" + "="*80)
        reporte.append("2. PERFIL DEMOGRÁFICO")
        reporte.append("="*80)
        
 #       if 'fcd edad' in self.df.columns:

    """