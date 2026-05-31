"""
Suite de Pruebas QA — Eco-Logistics Connect
Genera capturas de evidencia para cada caso.

Requisitos:
    pip install selenium webdriver-manager
Nota: Asegúrarse de que el servidor local esté corriendo (Live Server en VSCode) para que funcione la prueba

"""

import time
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ─────────────────────────────────────────────
# CONFIGURACIÓN  
# ─────────────────────────────────────────────
BASE_URL   = "http://127.0.0.1:5500/Eco_Logistics_Connect.html"
OUTPUT_DIR = "evidencias"
os.makedirs(OUTPUT_DIR, exist_ok=True)

resultados = {"PASS": 0, "FAIL": 0, "ERROR": 0}


# ─────────────────────────────────────────────
# UTILIDADES
# ─────────────────────────────────────────────
def iniciar_driver() -> webdriver.Chrome:
    opts = Options()
    # opts.add_argument("--headless")   # descomentar para CI/CD
    opts.add_argument("--window-size=1280,900")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opts,
    )
    driver.implicitly_wait(3)
    return driver


def captura(driver: webdriver.Chrome, nombre: str) -> str:
    ts   = datetime.now().strftime("%H%M%S")
    path = os.path.join(OUTPUT_DIR, f"{ts}_{nombre}.png")
    driver.save_screenshot(path)
    print(f"  📸  Captura: {path}")
    return path


def reporte(req_id: str, descripcion: str, estado: str, detalle: str = ""):
    icono = "✅" if estado == "PASS" else ("❌" if estado == "FAIL" else "⚠️ ")
    resultados[estado] = resultados.get(estado, 0) + 1
    print(f"  {icono}  [{req_id}] {descripcion} → {estado}  {detalle}")


def wait_for(driver, by, selector, timeout=6):
    """Espera a que el elemento exista y retorna limpio."""
    el = WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, selector))
    )
    el.clear()
    return el


def ir_tab(driver, tab_id: str):
    """
    Hace clic en la pestaña del nuevo HTML.
    Los IDs en Eco_Logistics_Connect.html son: tab-registro, tab-catalogo,
    tab-carrito, tab-repartidores  → igual que antes, sin cambios.
    """
    btn = WebDriverWait(driver, 6).until(
        EC.element_to_be_clickable((By.ID, f"tab-{tab_id}"))
    )
    btn.click()
    time.sleep(0.7)


def limpiar_storage(driver):
    driver.execute_script("localStorage.clear();")
    driver.refresh()
    time.sleep(1.0)


# ─────────────────────────────────────────────
# MÓDULO REGISTRO  (REQ-01 a REQ-04)
# ─────────────────────────────────────────────

def test_registro_longitud_minima(driver):
    """REQ-01: Contraseña < 8 chars → error visible."""
    try:
        driver.get(BASE_URL)
        time.sleep(0.9)
        wait_for(driver, By.ID, "password").send_keys("Ab1")   # solo 3 chars
        driver.find_element(By.ID, "submit").click()
        time.sleep(0.5)
        err = driver.find_element(By.ID, "err-pass-len")
        assert err.is_displayed(), "Error de longitud NO visible"
        captura(driver, "REQ01_pass_corta_error")
        reporte("REQ-01", "Longitud mínima (8 chars)", "PASS")
    except AssertionError as e:
        captura(driver, "REQ01_FAIL"); reporte("REQ-01", "Longitud mínima", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ01_ERROR"); reporte("REQ-01", "Longitud mínima", "ERROR", str(e))


def test_registro_mayuscula(driver):
    """REQ-02: Contraseña sin mayúscula → error visible."""
    try:
        driver.get(BASE_URL)
        time.sleep(0.9)
        wait_for(driver, By.ID, "password").send_keys("minuscula1")
        driver.find_element(By.ID, "submit").click()
        time.sleep(0.5)
        err = driver.find_element(By.ID, "err-pass-may")
        assert err.is_displayed(), "Error de mayúscula NO visible"
        captura(driver, "REQ02_sin_mayuscula")
        reporte("REQ-02", "Presencia de mayúscula", "PASS")
    except AssertionError as e:
        captura(driver, "REQ02_FAIL"); reporte("REQ-02", "Mayúscula", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ02_ERROR"); reporte("REQ-02", "Mayúscula", "ERROR", str(e))


def test_registro_digito(driver):
    """REQ-03: Contraseña sin dígito → error visible."""
    try:
        driver.get(BASE_URL)
        time.sleep(0.9)
        wait_for(driver, By.ID, "password").send_keys("SinNumero!")
        driver.find_element(By.ID, "submit").click()
        time.sleep(0.5)
        err = driver.find_element(By.ID, "err-pass-num")
        assert err.is_displayed(), "Error de dígito NO visible"
        captura(driver, "REQ03_sin_digito")
        reporte("REQ-03", "Presencia de dígito", "PASS")
    except AssertionError as e:
        captura(driver, "REQ03_FAIL"); reporte("REQ-03", "Dígito", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ03_ERROR"); reporte("REQ-03", "Dígito", "ERROR", str(e))


def test_registro_email(driver):
    """REQ-04: Emails inválidos muestran error; email válido es aceptado."""
    casos = [
        ("sinArroba.com",       False, "sin_arroba"),
        ("sin_dominio@",        False, "sin_dominio"),
        ("usuario@dominio.com", True,  "email_valido"),
    ]
    try:
        for email, esperado_ok, sufijo in casos:
            driver.get(BASE_URL)
            time.sleep(0.6)
            # En el nuevo HTML el email dispara validación con oninput
            campo = wait_for(driver, By.ID, "email")
            campo.send_keys(email)
            # Disparar oninput manualmente por si el evento no se lanza
            driver.execute_script(
                "document.getElementById('email').dispatchEvent(new Event('input'));"
            )
            time.sleep(0.4)
            # También hacer clic en submit para forzar validación completa
            wait_for(driver, By.ID, "username").send_keys("TestUser")
            wait_for(driver, By.ID, "password").send_keys("Valida1234")
            driver.find_element(By.ID, "submit").click()
            time.sleep(0.5)

            err = driver.find_element(By.ID, "err-email")
            ok  = driver.find_element(By.ID, "ok-email")
            if esperado_ok:
                assert ok.is_displayed(),  f"Email válido '{email}' no aceptado"
            else:
                assert err.is_displayed(), f"Email inválido '{email}' sin error"
            captura(driver, f"REQ04_email_{sufijo}")

        reporte("REQ-04", "Formato de email (@ y dominio)", "PASS")
    except AssertionError as e:
        captura(driver, "REQ04_FAIL"); reporte("REQ-04", "Formato email", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ04_ERROR"); reporte("REQ-04", "Formato email", "ERROR", str(e))


# ─────────────────────────────────────────────
# MÓDULO CATÁLOGO  (REQ-05 y REQ-06)
# ─────────────────────────────────────────────

def test_boton_deshabilitado_stock_cero(driver):
    """REQ-05: Botón deshabilitado cuando stock == 0."""
    try:
        driver.get(BASE_URL)
        ir_tab(driver, "catalogo")
        boton = WebDriverWait(driver, 6).until(
            EC.presence_of_element_located((By.ID, "btn_producto_agotado"))
        )
        assert not boton.is_enabled(), "Botón de producto agotado debería estar DESHABILITADO"
        captura(driver, "REQ05_boton_stock_cero_disabled")
        reporte("REQ-05", "Botón deshabilitado si stock==0", "PASS")
    except AssertionError as e:
        captura(driver, "REQ05_FAIL"); reporte("REQ-05", "Botón stock==0", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ05_ERROR"); reporte("REQ-05", "Botón stock==0", "ERROR", str(e))


def test_actualizacion_stock_tras_compra(driver):
    """
    REQ-06: El stock se actualiza en el catálogo tras simular una compra.

    CAMBIO respecto al HTML anterior:
    - La clase del badge pasó de 'stock-badge' → 'stock-tag'
    - El texto del botón pasó de 'Simular Compra' → 'Simular venta'
    """
    try:
        driver.get(BASE_URL)
        ir_tab(driver, "catalogo")

        # stock-tag es la nueva clase en Eco_Logistics_Connect.html
        stock_antes = WebDriverWait(driver, 6).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 "//button[@id='btn_producto_1']"
                 "/preceding-sibling::div[contains(@class,'stock-tag')]")
            )
        ).text

        # Texto del botón actualizado: "Simular venta"
        driver.find_element(
            By.XPATH, "//button[contains(text(),'Simular venta')]"
        ).click()
        time.sleep(0.7)

        stock_despues = driver.find_element(
            By.XPATH,
            "//button[@id='btn_producto_1']"
            "/preceding-sibling::div[contains(@class,'stock-tag')]"
        ).text

        assert stock_antes != stock_despues, (
            f"Stock no cambió: '{stock_antes}' == '{stock_despues}'"
        )
        captura(driver, "REQ06_stock_actualizado")
        reporte("REQ-06", "Stock actualizado tras compra", "PASS",
                f"'{stock_antes}' → '{stock_despues}'")
    except AssertionError as e:
        captura(driver, "REQ06_FAIL"); reporte("REQ-06", "Stock actualizado", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ06_ERROR"); reporte("REQ-06", "Stock actualizado", "ERROR", str(e))


# ─────────────────────────────────────────────
# MÓDULO CARRITO  (REQ-07 y REQ-08)
# ─────────────────────────────────────────────

def _agregar_al_pedido(driver):
    """Agrega la Palta Hass (id=1, disponible) al pedido."""
    driver.get(BASE_URL)
    ir_tab(driver, "catalogo")
    WebDriverWait(driver, 6).until(
        EC.element_to_be_clickable((By.ID, "btn_producto_1"))
    ).click()
    time.sleep(0.5)


def test_iva_19_porciento(driver):
    """
    REQ-07: IVA == 19% exacto del subtotal.

    CAMBIO: las filas usan clase 'totals-row'. En el nuevo HTML el panel
    de totales solo aparece cuando hay items en el carrito (totals-card
    visible). Se agrega producto antes de navegar al carrito.
    """
    try:
        limpiar_storage(driver)
        _agregar_al_pedido(driver)
        ir_tab(driver, "carrito")

        # Esperar a que el panel de totales sea visible
        WebDriverWait(driver, 6).until(
            EC.visibility_of_element_located((By.ID, "totals-card"))
        )

        filas = driver.find_elements(By.CLASS_NAME, "totals-row")
        # filas[0]=subtotal, [1]=IVA, [2]=despacho, [3]=total (clase 'main')
        subtotal_txt = filas[0].find_elements(By.TAG_NAME, "span")[1].text
        iva_txt      = filas[1].find_elements(By.TAG_NAME, "span")[1].text

        subtotal     = int(subtotal_txt.replace("$","").replace(".","").replace(",",""))
        iva          = int(iva_txt.replace("$","").replace(".","").replace(",",""))
        iva_esperado = round(subtotal * 0.19)

        assert iva == iva_esperado, (
            f"IVA incorrecto: calculado=${iva}, esperado=${iva_esperado} (19% de ${subtotal})"
        )
        captura(driver, "REQ07_IVA_correcto")
        reporte("REQ-07", "IVA 19% sobre subtotal", "PASS",
                f"subtotal=${subtotal} → IVA={iva}")
    except AssertionError as e:
        captura(driver, "REQ07_FAIL"); reporte("REQ-07", "IVA 19%", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ07_ERROR"); reporte("REQ-07", "IVA 19%", "ERROR", str(e))


def test_despacho_fijo_3500(driver):
    """REQ-08: Despacho fijo == $3.500."""
    try:
        driver.get(BASE_URL)
        ir_tab(driver, "carrito")

        WebDriverWait(driver, 6).until(
            EC.visibility_of_element_located((By.ID, "totals-card"))
        )

        filas        = driver.find_elements(By.CLASS_NAME, "totals-row")
        despacho_txt = filas[2].find_elements(By.TAG_NAME, "span")[1].text
        despacho     = int(despacho_txt.replace("$","").replace(".","").replace(",",""))

        assert despacho == 3500, f"Despacho incorrecto: ${despacho} (esperado $3.500)"
        captura(driver, "REQ08_despacho_fijo_3500")
        reporte("REQ-08", "Despacho fijo $3.500", "PASS", f"despacho=${despacho}")
    except AssertionError as e:
        captura(driver, "REQ08_FAIL"); reporte("REQ-08", "Despacho $3.500", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ08_ERROR"); reporte("REQ-08", "Despacho $3.500", "ERROR", str(e))


# ─────────────────────────────────────────────
# MÓDULO REPARTIDORES  (REQ-09 y REQ-10)
# ─────────────────────────────────────────────

def test_filtro_repartidores_disponibles(driver):
    """
    REQ-09: Solo repartidores Disponibles pueden ser asignados.

    CAMBIO: el texto del botón pasó de 'Asignar Repartidor' → 'Asignar ruta'
    El ID filtro-info existe en el nuevo HTML pero se muestra con display:none
    hasta que se ejecuta la asignación.
    """
    try:
        driver.get(BASE_URL)
        ir_tab(driver, "repartidores")

        # Nuevo texto del botón en Eco_Logistics_Connect.html
        driver.find_element(
            By.XPATH, "//button[contains(text(),'Asignar ruta')]"
        ).click()
        time.sleep(0.7)

        info_el = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "filtro-info"))
        )
        info = info_el.text
        assert "Disponible" in info, f"Texto de filtro no menciona 'Disponible': {info}"

        # Verificar que no se asignó un repartidor ocupado
        ocupados_sel = driver.find_elements(
            By.XPATH,
            "//div[contains(@class,'rep-card') and contains(@class,'selected')]"
            "//span[contains(@class,'status-ocupado')]"
        )
        assert len(ocupados_sel) == 0, "¡Se asignó un repartidor OCUPADO!"
        captura(driver, "REQ09_filtro_disponibles")
        reporte("REQ-09", "Filtro repartidores Disponible", "PASS", info)
    except AssertionError as e:
        captura(driver, "REQ09_FAIL"); reporte("REQ-09", "Filtro disponibles", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ09_ERROR"); reporte("REQ-09", "Filtro disponibles", "ERROR", str(e))


def test_prioridad_gps_mas_cercano(driver):
    """
    REQ-10: El sistema asigna al repartidor Disponible con GPS más cercano.

    CAMBIO: mismo que REQ-09 — botón dice 'Asignar ruta'.
    Coordenadas apuntan a R03 Luis Méndez (-33.460, -70.660).
    """
    try:
        driver.get(BASE_URL)
        ir_tab(driver, "repartidores")

        lat_in = driver.find_element(By.ID, "lat-cliente")
        lat_in.clear(); lat_in.send_keys("-33.455")
        lng_in = driver.find_element(By.ID, "lng-cliente")
        lng_in.clear(); lng_in.send_keys("-70.658")

        # Texto actualizado
        driver.find_element(
            By.XPATH, "//button[contains(text(),'Asignar ruta')]"
        ).click()
        time.sleep(0.7)

        seleccionado = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 "//div[contains(@class,'rep-card') and contains(@class,'selected')]")
            )
        )
        nombre_asig = seleccionado.find_element(By.CLASS_NAME, "rep-name").text

        assert "R03" in nombre_asig or "Luis" in nombre_asig, (
            f"Esperado Luis Méndez (R03), asignado: '{nombre_asig}'"
        )
        captura(driver, "REQ10_repartidor_mas_cercano")
        reporte("REQ-10", "Prioridad GPS más cercano", "PASS", f"Asignado: {nombre_asig}")
    except AssertionError as e:
        captura(driver, "REQ10_FAIL"); reporte("REQ-10", "GPS más cercano", "FAIL", str(e))
    except Exception as e:
        captura(driver, "REQ10_ERROR"); reporte("REQ-10", "GPS más cercano", "ERROR", str(e))


# ─────────────────────────────────────────────
# RUNNER PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print("\n" + "═" * 62)
    print("  Eco-Logistics Connect — Suite de Pruebas QA")
    print(f"  {datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}")
    print("═" * 62)

    driver = iniciar_driver()
    try:
        print("\n📋  MÓDULO REGISTRO")
        test_registro_longitud_minima(driver)
        test_registro_mayuscula(driver)
        test_registro_digito(driver)
        test_registro_email(driver)

        print("\n📋  MÓDULO CATÁLOGO")
        test_boton_deshabilitado_stock_cero(driver)
        test_actualizacion_stock_tras_compra(driver)

        print("\n📋  MÓDULO CARRITO / PEDIDO")
        test_iva_19_porciento(driver)
        test_despacho_fijo_3500(driver)

        print("\n📋  MÓDULO REPARTIDORES")
        test_filtro_repartidores_disponibles(driver)
        test_prioridad_gps_mas_cercano(driver)

    finally:
        driver.quit()

    total = sum(resultados.values())
    print("\n" + "─" * 62)
    print(f"  RESUMEN FINAL  ({total} tests)")
    print(f"  ✅ PASS  : {resultados.get('PASS',  0)}")
    print(f"  ❌ FAIL  : {resultados.get('FAIL',  0)}")
    print(f"  ⚠️  ERROR : {resultados.get('ERROR', 0)}")
    print(f"  📁 Evidencias en → ./{OUTPUT_DIR}/")
    print("─" * 62 + "\n")


if __name__ == "__main__":
    main()
