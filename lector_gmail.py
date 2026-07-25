import imaplib
import email
from email.header import decode_header
import re
from Presupuesto import registrar_movimiento 

# Credenciales
EMAIL = "vsmv0205@gmail.com"
PASSWORD = "cbpmkivatmsoaccd" # Contraseña de 16 dígitos de Google

# Correos emisores de comprobantes (Ajustar según el banco)
REMITENTES_BILLETERAS = {
    "notificaciones@yape.pe": "Yape",
    "notificaciones@interbank.pe": "Plin", # Ajustar al banco que uses para Plin
    "plin@scotiabank.com.pe": "Plin"
}

def procesar_texto_y_registrar(cuerpo_correo, asunto_correo, remitente):
    # Expresión regular para encontrar el monto
    patron_monto = r"S/\s*(\d+(?:\.\d{1,2})?)"
    coincidencia = re.search(patron_monto, cuerpo_correo)
    
    if coincidencia:
        monto_extraido = coincidencia.group(1)
        billetera = REMITENTES_BILLETERAS[remitente]
        
        # Unir asunto y cuerpo en minúsculas para evaluar el tipo de operación
        texto_completo = (asunto_correo + " " + cuerpo_correo).lower()
        
        # Condicional para clasificar ingresos o gastos automáticamente
        if "te yapearon" in texto_completo or "recibiste" in texto_completo or "abono" in texto_completo:
            tipo_movimiento = "ingreso"
        else:
            tipo_movimiento = "gasto"
            
        registrar_movimiento(monto_extraido, tipo_movimiento, "Billetera Virtual", billetera)
        print(f"Registro automático exitoso: {tipo_movimiento.capitalize()} de S/ {monto_extraido} mediante {billetera}.")

def conectar_y_leer_boletas():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    # Buscar correos no leídos de los remitentes definidos
    for remitente in REMITENTES_BILLETERAS.keys():
        status, mensajes = mail.search(None, f'(FROM "{remitente}" UNSEEN)')
        
        for num in mensajes[0].split():
            status, data = mail.fetch(num, "(RFC822)")
            
            for response_part in data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # 1. Extraer y decodificar el asunto
                    asunto_bruto = msg.get("Subject", "")
                    decoded_asunto, encoding = decode_header(asunto_bruto)[0]
                    if isinstance(decoded_asunto, bytes):
                        asunto_correo = decoded_asunto.decode(encoding or "utf-8", errors="ignore")
                    else:
                        asunto_correo = str(decoded_asunto)
                    
                    # 2. Extraer el cuerpo del mensaje
                    cuerpo = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                cuerpo = part.get_payload(decode=True).decode(errors='ignore')
                    else:
                        cuerpo = msg.get_payload(decode=True).decode(errors='ignore')
                        
                    # 3. Llamada corregida con los TRES argumentos requeridos
                    procesar_texto_y_registrar(cuerpo, asunto_correo, remitente)
    
# Ejecutar el escáner
conectar_y_leer_boletas()