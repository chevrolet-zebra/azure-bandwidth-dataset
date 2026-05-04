from playwright.sync_api import sync_playwright
import time
import os
import csv
from datetime import datetime

REGIONS = [
    "Spain Central",
    "Sweden Central", 
    "Switzerland North",
    "Germany West Central",
    "Italy North",
    "Poland Central",
    "France Central",
    "UK South"
]

def run_speed_test_and_extract(page, region, file_path, csv_writer, csv_file):
    """Ejecuta test y extrae resultado inmediatamente"""
    print(f"\n{'='*50}")
    print(f"Probando región: {region}")
    print(f"{'='*50}")
    
    timestamp_start = datetime.now()
    
    try:
        # Seleccionar región
        region_select = page.locator("select").first
        region_select.select_option(label=region)
        time.sleep(1)
        
        # Subir archivo
        page.set_input_files("input[type='file']", file_path)
        time.sleep(1)
        
        # Hacer clic en Start
        start_button = page.locator("button:has-text('Start')")
        start_button.click(force=True)
        print(f"Test iniciado para {region} a las {timestamp_start.strftime('%H:%M:%S')}")
        
        # Esperar a que termine
        time.sleep(5)
        page.wait_for_selector("button:has-text('Start'):not([disabled])", timeout=180000)
        timestamp_end = datetime.now()
        print(f"Test completado para {region} a las {timestamp_end.strftime('%H:%M:%S')}")
        
        # Extraer resultado
        time.sleep(2)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(1)
        
        rows = page.locator("table tbody tr").all()
        if rows:
            last_row = rows[-1]
            cells = last_row.locator("td").all()
            
            if len(cells) >= 7:
                result = {
                    'timestamp': timestamp_end.isoformat(),
                    'filename': cells[0].inner_text().strip(),
                    'region': cells[1].inner_text().strip(),
                    'block_size': cells[2].inner_text().strip(),
                    'concurrency': cells[3].inner_text().strip(),
                    'file_size_mb': cells[4].inner_text().strip(),
                    'upload_time': cells[5].inner_text().strip(),
                    'upload_speed': cells[6].inner_text().strip()
                }
                
                csv_writer.writerow(result)
                csv_file.flush()
                
                print(f"  Velocidad: {result['upload_speed']}, Tiempo: {result['upload_time']}")
                return True
                
    except Exception as e:
        print(f"Error en {region}: {e}")
        error_result = {
            'timestamp': datetime.now().isoformat(),
            'filename': 'ERROR',
            'region': region,
            'block_size': 'N/A',
            'concurrency': 'N/A',
            'file_size_mb': 'N/A',
            'upload_time': 'N/A',
            'upload_speed': str(e)
        }
        csv_writer.writerow(error_result)
        csv_file.flush()
        return False

def main():
    file_path = os.path.abspath("test100mb.bin")
    
    if not os.path.exists(file_path):
        print(f"Error: No se encuentra {file_path}")
        return
    
    output_file = "azure_bandwidth_continuous.csv"
    file_exists = os.path.exists(output_file)
    
    with open(output_file, 'a', newline='') as csv_file:
        fieldnames = ['timestamp', 'filename', 'region', 'block_size', 'concurrency', 
                      'file_size_mb', 'upload_time', 'upload_speed']
        csv_writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        
        if not file_exists:
            csv_writer.writeheader()
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            print(f"\n{'#'*50}")
            print(f"Iniciando recolección: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'#'*50}")
            
            page.goto("https://www.azurespeed.com/Azure/UploadLargeFile", timeout=60000)
            page.wait_for_load_state("networkidle")
            
            # Aceptar consentimiento - mejorado
            try:
                consent_button = page.wait_for_selector("text=Consentir", timeout=10000)
                consent_button.click(force=True)
                print("Consentimiento aceptado")
                time.sleep(3)
            except Exception as e:
                print(f"Intentando método alternativo para cookies...")
                try:
                    page.click("button.fc-cta-consent", force=True, timeout=5000)
                    print("Consentimiento aceptado (alternativo)")
                    time.sleep(3)
                except:
                    print("Continuando sin aceptar cookies explícitamente")
            
            # Ejecutar tests
            for i, region in enumerate(REGIONS, 1):
                print(f"[{i}/{len(REGIONS)}]", end=" ")
                run_speed_test_and_extract(page, region, file_path, csv_writer, csv_file)
                time.sleep(2)
            
            print(f"\n{'#'*50}")
            print(f"Ciclo completado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Datos añadidos a: {output_file}")
            print(f"{'#'*50}\n")
            
            browser.close()

if __name__ == "__main__":
    main()