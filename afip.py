import base64
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zeep import Client
import jsonMan

WSAA_WSDL = "https://wsaahomo.afip.gov.ar/ws/services/LoginCms?WSDL"
WSFE_WSDL = "https://wswhomo.afip.gov.ar/wsfev1/service.asmx?WSDL"

CUIT = 20123456789
PTO_VTA = 1
CERT_PATH = "certificado.crt"
KEY_PATH = "privada.key"

def guardar_ta(token: str, sign: str, expiracion_iso: str = datetime.now() + timedelta(hours=12), ruta: str = "ta.json") -> None:
    ta = {
        "token": token,
        "sign": sign,
        "expiracion": expiracion_iso,  # Ej: root.findtext(".//expirationTime")
    }
    jsonMan.save_json("ta.json", ta)

def cargar_ta_vigente(ruta: str = "ta.json") -> tuple[str, str] | None:
    try:
        ta = jsonMan.load_json(ta.json)
        exp = datetime.fromisoformat(ta["expiracion"])
        # Margen de 5 minutos para no pedir un CAE justo cuando está por vencer
        if datetime.now(exp.tzinfo) < exp - timedelta(minutes=5):
            return ta["token"], ta["sign"]
    except:
        return None


def obtener_token_wsaa(servicio: str = "wsfe") -> tuple[str, str]:
    ahora = datetime.now(timezone(timedelta(hours=-3)))
    tra_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
    <loginTicketRequest version="1.0">
        <header>
            <uniqueId>{int(ahora.timestamp())}</uniqueId>
            <generationTime>{(ahora - timedelta(minutes=10)).isoformat()}</generationTime>
            <expirationTime>{(ahora + timedelta(minutes=10)).isoformat()}</expirationTime>
        </header>
        <service>{servicio}</service>
    </loginTicketRequest>"""

    # Firmar TRA en formato CMS (DER) usando OpenSSL
    cms_der = subprocess.check_output(
        [
            "openssl", "cms", "-sign",
            "-signer", CERT_PATH,
            "-inkey", KEY_PATH,
            "-outform", "DER",
            "-nodetach",
        ],
        input=tra_xml.encode("utf-8"),
    )
    cms_b64 = base64.b64encode(cms_der).decode("ascii")

    wsaa = Client(WSAA_WSDL)
    respuesta_xml = wsaa.service.loginCms(cms_b64)
    root = ET.fromstring(respuesta_xml)

    token = root.findtext(".//token")
    sign = root.findtext(".//sign")
    
    guardar_ta(token, sign)
    
    return token, sign


def emitir_factura_c(token: str, sign: str, importe_total: float) -> dict:
    wsfe = Client(WSFE_WSDL)
    auth = {"Token": token, "Sign": sign, "Cuit": CUIT}
    cbte_tipo = 11  # 11 = Factura C (Monotributo) | 6 = Factura B (RI)

    # 1. Consultar último comprobante autorizado
    ultimo = wsfe.service.FECompUltimoAutorizado(
        Auth=auth, PtoVta=PTO_VTA, CbteTipo=cbte_tipo
    )
    prox_nro = ultimo.CbteNro + 1
    hoy_str = datetime.now().strftime("%Y%m%d")

    # 2. Solicitar CAE
    req = {
        "FeCabReq": {
            "CantReg": 1,
            "PtoVta": PTO_VTA,
            "CbteTipo": cbte_tipo,
        },
        "FeDetReq": {
            "FECAEDetRequest": [
                {
                    "Concepto": 1,               # 1 = Productos
                    "DocTipo": 99,               # 99 = Consumidor Final (sin identificar)
                    "DocNro": 0,
                    "CbteDesde": prox_nro,
                    "CbteHasta": prox_nro,
                    "CbteFch": hoy_str,
                    "ImpTotal": importe_total,
                    "ImpTotConc": 0,
                    "ImpNeto": importe_total,    # En Factura C coincide con ImpTotal
                    "ImpOpEx": 0,
                    "ImpTrib": 0,
                    "ImpIVA": 0,
                    "MonId": "PES",
                    "MonCotiz": 1,
                    "CondicionIVAReceptorId": 5, # 5 = Consumidor Final (obligatorio)
                }
            ]
        },
    }

    res = wsfe.service.FECAESolicitar(Auth=auth, FeCAEReq=req)
    det = res.FeDetResp.FECAEDetResponse[0]
    return {
        "resultado": det.Resultado,   # "A" = Aprobado, "R" = Rechazado
        "nro": prox_nro,
        "cae": det.CAE,
        "vto_cae": det.CAEFchVto,
        "observaciones": det.Observaciones,
        "errores": res.Errors,
    }