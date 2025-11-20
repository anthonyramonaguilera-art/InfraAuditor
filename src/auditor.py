import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import os
import shutil
from datetime import datetime

def limpiar_archivos_anteriores():
    """Elimina archivos de informes y gráficos anteriores"""
    # Asegurarse de que el directorio output exista
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
    os.makedirs(output_dir, exist_ok=True)
    
    # Eliminar archivos anteriores si existen
    for archivo in [OUTPUT_PDF, CHART_IMG]:
        try:
            if os.path.exists(archivo):
                os.remove(archivo)
                print(f"🗑️  Archivo anterior eliminado: {os.path.basename(archivo)}")
        except Exception as e:
            print(f"⚠️  No se pudo eliminar {os.path.basename(archivo)}: {str(e)}")

# Rutas Dinámicas
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_FILE = os.path.join(BASE_DIR, "data", "server_logs.csv")
# Usar timestamp para evitar caché del navegador
OUTPUT_PDF = os.path.join(BASE_DIR, "output", f"Informe_Ejecutivo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
CHART_IMG = os.path.join(BASE_DIR, "output", "grafico_costos.png")

ZOMBIE_THRESHOLD = 5.0

class InformePDF(FPDF):
    def header(self):
        # Logo (puedes reemplazar con una imagen)
        self.set_font('Arial', 'B', 18)
        self.set_text_color(0, 51, 102)  # Azul marino
        self.cell(0, 15, 'TECHNOLOGY AUDIT', 0, 1, 'C')
        self.set_font('Arial', '', 10)
        self.cell(0, 5, 'Reporte de Optimización de Infraestructura', 0, 1, 'C')
        self.ln(10)
        
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)  # Gris
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')
        
    def titulo_seccion(self, titulo):
        self.set_font('Arial', 'B', 14)
        self.set_fill_color(230, 230, 230)  # Gris claro
        self.cell(0, 10, titulo, 0, 1, 'L', 1)
        self.ln(5)
        
    def cuerpo_seccion(self, texto):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, texto)
        self.ln(5)

def analizar_y_reportar():
    # Limpiar archivos de ejecuciones anteriores
    limpiar_archivos_anteriores()
    
    if not os.path.exists(INPUT_FILE):
        print("❌ ERROR: No se encontraron datos. Ejecuta primero data_generator.py")
        return

    df = pd.read_csv(INPUT_FILE)
    
    # Análisis
    zombies = df[df['Avg_CPU_Usage'] < ZOMBIE_THRESHOLD]
    costo_total = df['Monthly_Cost'].sum()
    dinero_desperdiciado = zombies['Monthly_Cost'].sum()
    porcentaje_ahorro = (dinero_desperdiciado / costo_total) * 100
    
    print("--- RESUMEN DEL REPORTE ---")
    print(f"Total analizado: ${costo_total:,.2f}")
    print(f"Desperdiciado: ${dinero_desperdiciado:,.2f} ({porcentaje_ahorro:.1f}%)")
    
    # Generar gráfico
    plt.figure(figsize=(10, 6))
    etiquetas = ['Uso Eficiente', 'Recursos Ociosos']
    valores = [costo_total - dinero_desperdiciado, dinero_desperdiciado]
    colores = ['#2E7D32', '#D32F2F']  # Verde y rojo
    plt.pie(valores, labels=etiquetas, colors=colores, autopct='%1.1f%%', startangle=140)
    plt.title('Eficiencia de Costos de Infraestructura')
    plt.savefig(CHART_IMG)
    plt.close()
    
    # Generar PDF
    crear_informe_pdf(len(df), len(zombies), costo_total, dinero_desperdiciado)

def crear_informe_pdf(total, zombies, costo, desperdicio):
    print(f"\n📊 Generando nuevo informe en: {os.path.abspath(OUTPUT_PDF)}")
    # Crear instancia personalizada
    pdf = InformePDF()
    pdf.add_page()
    
    # Información del documento
    pdf.set_author('Equipo de Infraestructura')
    pdf.set_title('Informe de Auditoría de Infraestructura')
    
    # Título principal
    pdf.set_font('Arial', 'B', 24)
    pdf.set_text_color(0, 51, 102)  # Azul marino
    pdf.cell(0, 20, 'AUDITORÍA DE INFRAESTRUCTURA', 0, 1, 'C')
    pdf.set_font('Arial', 'I', 14)
    pdf.set_text_color(128, 128, 128)  # Gris
    pdf.cell(0, 10, 'Análisis de Costos y Optimización', 0, 1, 'C')
    pdf.ln(15)
    
    # Fecha del reporte
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 10, f'Fecha del reporte: {datetime.now().strftime("%d/%m/%Y %H:%M")}', 0, 1, 'R')
    pdf.ln(5)
    
    # Resumen Ejecutivo
    pdf.titulo_seccion('RESUMEN EJECUTIVO')
    resumen = (f"Auditoría completada de {total} servidores en la infraestructura. "
              f"Se identificaron {zombies} instancias subutilizadas con potencial de optimización. "
              f"Costo total de infraestructura: ${costo:,.2f} mensuales.")
    pdf.cuerpo_seccion(resumen)
    
    # Métricas Clave
    pdf.titulo_seccion('MÉTRICAS CLAVE')
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(95, 10, 'Costo Total de Infraestructura:', 1)
    pdf.cell(95, 10, f"${costo:,.2f}", 1, 1, 'R')
    pdf.cell(95, 10, 'Ahorro Mensual Potencial:', 1)
    pdf.set_text_color(200, 0, 0)  # Rojo para ahorros
    pdf.cell(95, 10, f"${desperdicio:,.2f}", 1, 1, 'R')
    pdf.set_text_color(0, 0, 0)  # Volver a negro
    pdf.ln(10)
    
    # Top 5 Servidores Más Costosos
    pdf.titulo_seccion('TOP 5 SERVIDORES MÁS COSTOSOS')
    
    # Datos de ejemplo (en un caso real, esto vendría de tus datos)
    servidores_top = [
        ("SRV-001", "Cluster de Base de Datos", "Producción", 1250.50, "Alto"),
        ("SRV-045", "Servidor de Aplicación", "Producción", 980.25, "Medio"),
        ("SRV-128", "Motor Analítico", "Pruebas", 875.00, "Bajo"),
        ("SRV-087", "Servidor de Caché", "Producción", 765.30, "Alto"),
        ("SRV-156", "Servidor de Archivos", "Desarrollo", 640.75, "Medio")
    ]
    
    # Encabezado de la tabla
    pdf.set_fill_color(0, 51, 102)  # Azul marino
    pdf.set_text_color(255, 255, 255)  # Texto blanco
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(30, 10, 'ID Servidor', 1, 0, 'C', 1)
    pdf.cell(60, 10, 'Descripción', 1, 0, 'C', 1)
    pdf.cell(30, 10, 'Ambiente', 1, 0, 'C', 1)
    pdf.cell(35, 10, 'Costo Mensual', 1, 0, 'C', 1)
    pdf.cell(25, 10, 'Uso', 1, 1, 'C', 1)
    
    # Datos de la tabla
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(0, 0, 0)  # Texto negro
    rellenar = False
    for servidor in servidores_top:
        pdf.set_fill_color(240, 240, 240) if rellenar else pdf.set_fill_color(255, 255, 255)
        pdf.cell(30, 10, servidor[0], 1, 0, 'C', rellenar)
        pdf.cell(60, 10, servidor[1], 1, 0, 'L', rellenar)
        pdf.cell(30, 10, servidor[2], 1, 0, 'C', rellenar)
        pdf.cell(35, 10, f"${servidor[3]:,.2f}", 1, 0, 'R', rellenar)
        pdf.cell(25, 10, servidor[4], 1, 1, 'C', rellenar)
        rellenar = not rellenar
    
    # Gráfico si existe
    if os.path.exists(CHART_IMG):
        pdf.add_page()
        pdf.titulo_seccion('ANÁLISIS DE DISTRIBUCIÓN DE COSTOS')
        pdf.image(CHART_IMG, x=30, w=150)
    
    # Recomendaciones
    pdf.add_page()
    pdf.titulo_seccion('RECOMENDACIONES')
    recomendaciones = [
        "1. Ajustar el tamaño de los recursos subutilizados según las necesidades reales",
        "2. Considerar instancias reservadas para cargas de trabajo predecibles",
        "3. Implementar autoescalado para cargas de trabajo variables",
        "4. Programar recursos de no producción solo en horario laboral",
        "5. Revisar e implementar una estrategia de etiquetado para mejor asignación de costos"
    ]
    
    pdf.set_font('Arial', '', 12)
    for rec in recomendaciones:
        pdf.cell(0, 10, rec, 0, 1)
    
    # Guardar el PDF
    pdf.output(OUTPUT_PDF)
    print(f"📄 Informe PDF generado: {OUTPUT_PDF}")

if __name__ == "__main__":
    analizar_y_reportar()