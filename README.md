# Kiosquito

Aplicación de escritorio para la gestión de punto de venta (POS) de un kiosco o comercio chico, desarrollada en **Python** con **PyQt6** y **SQLite**.

## Funcionalidades

* **Punto de venta y carrito:** Selección de productos por doble clic, filtro por categorías, control de cantidades, cálculo de total en tiempo real y selección de medios de pago (configurables desde `settings.json`).
* **Gestión de catálogo (ABM):** Alta, modificación y eliminación de productos y categorías con validación de duplicados e integridad referencial en SQLite.
* **Control de caja y ventas:** Registro de tickets del día (`VentasHoy`), historial de totales diarios (`ventas`), recálculo de totales y anulación de tickets.
* **Facturación electrónica ARCA / AFIP *(en desarrollo)*:** Módulo `afip.py` preparado para autenticación WSAA (con caché de Ticket de Acceso en `ta.json`) y emisión de comprobantes electrónicos vía WSFEv1 en entorno de homologación.

## Estructura del proyecto

```text
Kiosquito/
├── Main.py         # Interfaz gráfica principal (PyQt6) y lógica de eventos
├── Kiosco.ui       # Diseño de la interfaz (Qt Designer)
├── Sqlite.py       # Capa de acceso a datos sobre Kioscodb.db
├── Classes.py      # Lógica del carrito de compras (clase Carro)
├── jsonMan.py      # Utilidades de lectura y escritura de archivos JSON
├── afip.py         # Integración con Web Services SOAP de ARCA/AFIP
├── settings.json   # Configuración local (medios de pago, etc.)
└── Kioscodb.db     # Base de datos SQLite
```

## Requisitos

* Python 3.10 o superior
* OpenSSL instalado en el sistema *(solo necesario para la firma de comprobantes en `afip.py`)*
* Dependencias de Python:
  * `PyQt6`
  * `zeep` *(para el módulo de facturación electrónica)*

## Instalación y uso

1. **Clonar el repositorio y entrar a la carpeta:**
   ```bash
   git clone <url-del-repositorio>
   cd Kiosquito
   ```

2. **Crear y activar un entorno virtual:**
   ```bash
   python -m venv venv
   # Linux / macOS (bash/zsh):
   source venv/bin/activate
   # Linux (fish):
   source venv/bin/activate.fish
   # Windows:
   venv\Scripts\activate
   ```

3. **Instalar las dependencias:**
   ```bash
   python -m pip install PyQt6 zeep
   ```

4. **Configurar `settings.json`:**
   Asegurate de tener un archivo `settings.json` en la raíz con los medios de pago disponibles, por ejemplo:
   ```json
   {
       "payment_method": ["Efectivo", "Débito", "Transferencia"]
   }
   ```

5. **Ejecutar la aplicación:**
   ```bash
   python Main.py
   ```

## Notas sobre facturación (ARCA / AFIP)

Para usar `afip.py` es necesario configurar tu CUIT, punto de venta y contar con un certificado digital (`.crt`) y clave privada (`.key`) generados mediante OpenSSL y autorizados en el portal de ARCA. Recordá agregar `*.key`, `*.crt` y `ta.json` a tu `.gitignore` para no subir credenciales al repositorio.
