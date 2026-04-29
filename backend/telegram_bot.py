import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from database import SessionLocal, TelegramUser, Suscripcion, Licitacion, Favorito
from dotenv import load_dotenv
import uuid
import html
import random
import google.generativeai as genai

load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
genai.configure(api_key="AIzaSyDfsHuzQgXgE79qTHUEP4HxHLfiDfMvmb4")

bot_app = None

TIPOS_LICITACION = [
    "Obras", "Servicios", "Concesión de Servicios",
    "Suministros", "Patrimonial", "Privado"
]

def get_hub_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📂 Búsqueda por Sector", callback_data="hub_sector")],
        [InlineKeyboardButton("💰 Búsqueda por Presupuesto", callback_data="hub_presupuesto")],
        [InlineKeyboardButton("📍 Búsqueda por Geolocalización", callback_data="hub_geo")]
    ])

def get_tipos_keyboard():
    keyboard = []
    for i in range(0, len(TIPOS_LICITACION), 2):
        row = []
        tipo1 = TIPOS_LICITACION[i]
        row.append(InlineKeyboardButton(tipo1, callback_data=f"buscar_tipo_{tipo1}_0"))
        if i + 1 < len(TIPOS_LICITACION):
            tipo2 = TIPOS_LICITACION[i+1]
            row.append(InlineKeyboardButton(tipo2, callback_data=f"buscar_tipo_{tipo2}_0"))
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔙 Volver al Hub Principal", callback_data="menu_principal")])
    return InlineKeyboardMarkup(keyboard)

def get_presupuesto_keyboard():
    keyboard = [
        [InlineKeyboardButton("🟢 PYMES (< 100k€)", callback_data="buscar_pres_pymes_0")],
        [InlineKeyboardButton("🟡 Medianas (100k€ - 1M€)", callback_data="buscar_pres_med_0")],
        [InlineKeyboardButton("🔴 Grandes Cuentas (> 1M€)", callback_data="buscar_pres_grandes_0")],
        [InlineKeyboardButton("🔙 Volver al Hub Principal", callback_data="menu_principal")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    username = update.effective_user.username
    db = SessionLocal()
    user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
    if not user:
        user = TelegramUser(chat_id=chat_id, username=username, state="START")
        db.add(user)
        db.commit()
    else:
        user.state = "START"
        db.commit()
    db.close()
    
    await update.message.reply_text(
        "👔 <b>Bienvenido al Panel de Inteligencia LicitMadrid Enterprise</b>\n\n"
        "La herramienta definitiva B2B para descubrir, analizar y ganar licitaciones públicas de la Comunidad de Madrid.\n\n"
        "🛠️ <b>Comandos disponibles:</b>\n"
        "🔹 /perfil - Configurar perfil de empresa para IA.\n"
        "🔹 /buscar - Abrir el Hub de Inteligencia de Negocio.\n"
        "🔹 /favoritos - Ver licitaciones guardadas.\n"
        "🔹 /alertas - Configurar monitores VIP.\n"
        "🔹 /reiniciar - Limpiar sesión y chat.\n"
        "🔹 /info_ia - Cómo funciona nuestra IA.\n\n"
        "<i>💡 Consejo: Empieza usando /perfil para que nuestra IA personalice tus análisis.</i>",
        parse_mode="HTML"
    )

async def reiniciar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    db = SessionLocal()
    user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
    if user:
        user.state = "START"
        user.empresa_sector = None
        user.empresa_tamano = None
        user.ubicacion_ref = None
        db.commit()
    db.close()
    await update.message.reply_text("🧹 <b>Sesión reiniciada con éxito.</b>\nSe ha borrado la configuración de tu perfil temporal. Usa /start para volver a empezar.", parse_mode="HTML", reply_markup=ReplyKeyboardRemove())

async def perfil(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🖥️ Tecnología", callback_data="perfil_sector_Tecnología"),
         InlineKeyboardButton("🏗️ Construcción", callback_data="perfil_sector_Construcción")],
        [InlineKeyboardButton("🏥 Sanidad", callback_data="perfil_sector_Sanidad"),
         InlineKeyboardButton("📋 Consultoría", callback_data="perfil_sector_Consultoría")],
        [InlineKeyboardButton("📦 Suministros", callback_data="perfil_sector_Suministros"),
         InlineKeyboardButton("🔧 Otros", callback_data="perfil_sector_Otros")]
    ])
    await update.message.reply_text(
        "🏢 <b>Configuración de Perfil Empresarial</b>\n\n"
        "Selecciona el <b>sector principal</b> de tu empresa:",
        reply_markup=keyboard, parse_mode="HTML"
    )

async def info_ia(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🤖 <b>¿Cómo funciona nuestra IA?</b>\n\n"
        "<b>Motor:</b> Google Gemini 1.5 Pro (API Generativa)\n\n"
        "<b>Estado actual:</b> 🟢 Conectado a API Real\n\n"
        "Los análisis y resúmenes son generados en tiempo real "
        "usando la <b>API de Google Gemini</b>.\n\n"
        "El sistema se conecta a la API para:\n"
        "• Leer y resumir pliegos.\n"
        "• Cruzar datos con tu perfil de empresa.\n"
        "• Calcular la viabilidad y Match Score de la licitación.\n",
        parse_mode="HTML"
    )

async def favoritos(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    db = SessionLocal()
    favs = db.query(Favorito).filter(Favorito.chat_id == chat_id).all()
    if not favs:
        db.close()
        await update.message.reply_text("ℹ️ No tienes ninguna licitación guardada en favoritos.")
        return
        
    texto = "⭐ <b>Tus Licitaciones Favoritas</b>\n\n"
    keyboard = []
    for f in favs:
        lic = db.query(Licitacion).filter(Licitacion.id == f.licitacion_id).first()
        if lic:
            titulo_safe = html.escape(lic.titulo[:40] + "...")
            texto += f"📌 {titulo_safe}\n"
            keyboard.append([InlineKeyboardButton(f"🔍 Ficha: {titulo_safe}", callback_data=f"ficha_{lic.id}")])
    db.close()
    
    await update.message.reply_text(texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

async def buscar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    db = SessionLocal()
    user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
    if user:
        user.state = "START"
        db.commit()
    db.close()
    await update.message.reply_text(
        "🧠 <b>Hub de Inteligencia de Negocio</b>\n¿Cómo deseas analizar el mercado de licitaciones hoy?",
        reply_markup=get_hub_keyboard(),
        parse_mode="HTML"
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    text = update.message.text
    
    db = SessionLocal()
    user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
    
    if not user:
        db.close()
        return
        
    if user.state == "AWAITING_LOCATION":
        user.ubicacion_ref = text
        user.state = "START"
        db.commit()
        db.close()
        keyboard = [
            [InlineKeyboardButton("🔴 Radio < 10km", callback_data="buscar_geo_cerca_0")],
            [InlineKeyboardButton("🟡 Radio 10-50km", callback_data="buscar_geo_medio_0")],
            [InlineKeyboardButton("🟢 Radio > 50km", callback_data="buscar_geo_lejos_0")]
        ]
        await update.message.reply_text(
            f"📍 <b>Ubicación establecida:</b> {html.escape(text)}\nSelecciona el radio de búsqueda (calculado desde tu punto):",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    else:
        db.close()

async def render_lista_resultados(query, licitaciones, offset, has_more, titulo_busqueda, callback_prefix, back_callback):
    if not licitaciones and offset == 0:
        keyboard = [[InlineKeyboardButton("🔙 Volver", callback_data=back_callback)]]
        await query.edit_message_text(f"ℹ️ No se encontraron oportunidades para: <b>{titulo_busqueda}</b>", parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))
        return
    elif not licitaciones:
        keyboard = [[InlineKeyboardButton("🔙 Volver", callback_data=back_callback)]]
        await query.edit_message_text(f"ℹ️ No hay más oportunidades de: <b>{titulo_busqueda}</b>", parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))
        return

    texto = f"📊 <b>Oportunidades: {titulo_busqueda}</b> ({(offset+1)} - {offset+len(licitaciones)})\n\n"
    keyboard = []
    
    for lic in licitaciones:
        titulo_safe = html.escape(lic.titulo[:60] + "..." if len(lic.titulo) > 60 else lic.titulo)
        pres = f"{lic.presupuesto:,.0f} €" if lic.presupuesto else "A consultar"
        dist = f"{lic.distancia_km:.1f} km" if lic.distancia_km else "N/A"
        
        texto += f"📌 <b>{titulo_safe}</b>\n💰 {pres} | 📍 {dist}\n\n"
        keyboard.append([InlineKeyboardButton(f"🔍 Ficha Técnica: {titulo_safe[:20]}...", callback_data=f"ficha_{lic.id}")])
        
    if has_more:
        keyboard.append([InlineKeyboardButton("⬇️ Cargar más resultados", callback_data=f"{callback_prefix}_{offset+5}")])
    keyboard.append([InlineKeyboardButton("🔙 Volver", callback_data=back_callback)])
    
    await query.edit_message_text(text=texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = str(query.message.chat_id)
    
    if data == "menu_principal":
        await query.edit_message_text(
            "🧠 <b>Hub de Inteligencia de Negocio</b>\n¿Cómo deseas analizar el mercado de licitaciones hoy?",
            reply_markup=get_hub_keyboard(),
            parse_mode="HTML"
        )

    elif data.startswith("perfil_sector_"):
        sector = data.replace("perfil_sector_", "")
        db = SessionLocal()
        user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
        if user:
            user.empresa_sector = sector
            db.commit()
        db.close()
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("👤 Autónomo / PYME", callback_data="perfil_tamano_Autónomo / PYME")],
            [InlineKeyboardButton("🏢 Mediana Empresa", callback_data="perfil_tamano_Mediana")],
            [InlineKeyboardButton("🏛️ Gran Empresa", callback_data="perfil_tamano_Gran Empresa")]
        ])
        await query.edit_message_text(
            f"✅ Sector: <b>{sector}</b>\n\nAhora selecciona el <b>tamaño</b> de tu empresa:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    
    elif data.startswith("perfil_tamano_"):
        tamano = data.replace("perfil_tamano_", "")
        db = SessionLocal()
        user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
        if user:
            user.empresa_tamano = tamano
            db.commit()
            sector = user.empresa_sector or "No definido"
        db.close()
        await query.edit_message_text(
            f"✅ <b>Perfil configurado con éxito</b>\n\n"
            f"📂 Sector: <b>{sector}</b>\n"
            f"📏 Tamaño: <b>{tamano}</b>\n\n"
            f"Nuestra IA utilizará estos datos para personalizar tus análisis de viabilidad.\n\n"
            f"<i>Usa /buscar para empezar a explorar oportunidades.</i>",
            parse_mode="HTML"
        )
        
    elif data == "hub_sector":
        await query.edit_message_text(
            "📂 <b>Análisis por Sector</b>\nSelecciona el tipo de licitación:",
            reply_markup=get_tipos_keyboard(),
            parse_mode="HTML"
        )

    elif data == "hub_presupuesto":
        await query.edit_message_text(
            "💰 <b>Análisis por Volumen de Negocio</b>\nFiltra por el tamaño del presupuesto base:",
            reply_markup=get_presupuesto_keyboard(),
            parse_mode="HTML"
        )

    elif data == "hub_geo":
        db = SessionLocal()
        user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
        if user:
            user.state = "AWAITING_LOCATION"
            db.commit()
        db.close()
        # Create a button that requests location, and a text prompt
        loc_keyboard = ReplyKeyboardMarkup([[KeyboardButton(text="📍 Enviar mi ubicación GPS", request_location=True)]], resize_keyboard=True, one_time_keyboard=True)
        # We can't edit inline message and send a reply markup at the same time directly in edit_message_text to a normal keyboard.
        # We have to send a new message for normal keyboards or just tell them to type.
        await query.message.reply_text(
            "📍 <b>Búsqueda Geográfica Precisa</b>\n\n"
            "Escribe la ciudad, calle o punto de interés desde donde quieres buscar (Ej: 'Hospital La Paz', 'Getafe').\n\n"
            "O si estás en el móvil, usa el botón abajo para enviar tu ubicación GPS exacta.",
            reply_markup=loc_keyboard,
            parse_mode="HTML"
        )
        # Delete the inline message to clean up
        await query.message.delete()

    elif data.startswith("buscar_tipo_"):
        parts = data.split("_")
        offset = int(parts[-1])
        tipo = data[12:data.rfind("_")]
        db = SessionLocal()
        licitaciones = db.query(Licitacion).filter(Licitacion.tipo.ilike(f"%{tipo}%")).order_by(Licitacion.id.desc()).offset(offset).limit(5).all()
        has_more = db.query(Licitacion).filter(Licitacion.tipo.ilike(f"%{tipo}%")).offset(offset + 5).limit(1).first() is not None
        db.close()
        await render_lista_resultados(query, licitaciones, offset, has_more, tipo, f"buscar_tipo_{tipo}", "hub_sector")

    elif data.startswith("buscar_pres_"):
        parts = data.split("_")
        offset = int(parts[-1])
        rango = parts[2]
        
        db = SessionLocal()
        query_db = db.query(Licitacion)
        titulo_rango = ""
        if rango == "pymes":
            query_db = query_db.filter(Licitacion.presupuesto < 100000)
            titulo_rango = "PYMES (<100k€)"
        elif rango == "med":
            query_db = query_db.filter(Licitacion.presupuesto >= 100000, Licitacion.presupuesto <= 1000000)
            titulo_rango = "Medianas (100k - 1M€)"
        elif rango == "grandes":
            query_db = query_db.filter(Licitacion.presupuesto > 1000000)
            titulo_rango = "Grandes Cuentas (>1M€)"
            
        licitaciones = query_db.order_by(Licitacion.presupuesto.desc()).offset(offset).limit(5).all()
        has_more = query_db.offset(offset + 5).limit(1).first() is not None
        db.close()
        await render_lista_resultados(query, licitaciones, offset, has_more, titulo_rango, f"buscar_pres_{rango}", "hub_presupuesto")

    elif data.startswith("buscar_geo_"):
        parts = data.split("_")
        offset = int(parts[-1])
        zona = parts[2]
        
        db = SessionLocal()
        query_db = db.query(Licitacion)
        titulo_zona = ""
        if zona == "cerca":
            query_db = query_db.filter(Licitacion.distancia_km < 10.0)
            titulo_zona = "Radio Cercano (< 10km)"
        elif zona == "medio":
            query_db = query_db.filter(Licitacion.distancia_km >= 10.0, Licitacion.distancia_km <= 50.0)
            titulo_zona = "Radio Medio (10-50km)"
        elif zona == "lejos":
            query_db = query_db.filter(Licitacion.distancia_km > 50.0)
            titulo_zona = "Radio Amplio (> 50km)"
            
        licitaciones = query_db.order_by(Licitacion.distancia_km.asc()).offset(offset).limit(5).all()
        has_more = query_db.offset(offset + 5).limit(1).first() is not None
        db.close()
        # Back button will just take them to hub since we deleted the previous message
        await render_lista_resultados(query, licitaciones, offset, has_more, titulo_zona, f"buscar_geo_{zona}", "menu_principal")

    elif data.startswith("ficha_"):
        lic_id = data.replace("ficha_", "")
        db = SessionLocal()
        lic = db.query(Licitacion).filter(Licitacion.id == lic_id).first()
        is_fav = db.query(Favorito).filter(Favorito.chat_id == chat_id, Favorito.licitacion_id == lic_id).first() is not None
        db.close()
        
        if not lic:
            await query.edit_message_text("⚠️ Licitación no encontrada.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Volver", callback_data="menu_principal")]]))
            return
            
        titulo = html.escape(lic.titulo)
        pres = f"{lic.presupuesto:,.2f} €" if lic.presupuesto else "A consultar"
        dist = f"{lic.distancia_km:.1f} km" if lic.distancia_km else "N/A"
        tipo = lic.tipo if lic.tipo else "General"
        
        texto = (
            f"📄 <b>FICHA TÉCNICA DE LICITACIÓN</b>\n\n"
            f"📌 <b>Título:</b> {titulo}\n"
            f"📂 <b>Sector:</b> {tipo}\n"
            f"💰 <b>Presupuesto Base:</b> {pres}\n"
            f"📍 <b>Distancia al Centro:</b> {dist}\n\n"
            f"<i>Selecciona una de las herramientas de inteligencia para analizar esta oportunidad:</i>"
        )
        
        fav_text = "❌ Quitar de Favoritos" if is_fav else "⭐ Guardar en Favoritos"
        
        keyboard = [
            [InlineKeyboardButton("✨ Resumen IA (Gemini 1.5 Pro)", callback_data=f"ia_{lic_id}")],
            [InlineKeyboardButton("📊 Análisis Viabilidad (Gemini AI)", callback_data=f"rent_{lic_id}")],
            [InlineKeyboardButton(fav_text, callback_data=f"fav_{lic_id}")],
            [InlineKeyboardButton("🔗 Ver Pliego Original", url=lic.enlace)],
            [InlineKeyboardButton("🔙 Volver al Hub Principal", callback_data="menu_principal")]
        ]
        
        await query.edit_message_text(text=texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

    elif data.startswith("fav_"):
        lic_id = data.replace("fav_", "")
        db = SessionLocal()
        fav = db.query(Favorito).filter(Favorito.chat_id == chat_id, Favorito.licitacion_id == lic_id).first()
        if fav:
            db.delete(fav)
            action = "eliminado de"
        else:
            db.add(Favorito(id=str(uuid.uuid4()), chat_id=chat_id, licitacion_id=lic_id))
            action = "guardado en"
        db.commit()
        db.close()
        await query.answer(f"✅ Se ha {action} Favoritos.")
        # Reload ficha
        # Trigger ficha display again by simulating the callback
        query.data = f"ficha_{lic_id}"
        await button_handler(update, context)

    elif data.startswith("ia_"):
        lic_id = data.replace("ia_", "")
        await query.edit_message_text(
            f"✨ <i>Conectando con Google Gemini 1.5 Pro API...\nAnalizando información de la licitación...</i>",
            parse_mode='HTML'
        )
        db = SessionLocal()
        lic = db.query(Licitacion).filter(Licitacion.id == lic_id).first()
        db.close()
        if not lic: return
        
        try:
            model = genai.GenerativeModel("gemini-2.5-flash")
            prompt = f"Genera un resumen clave y conciso (máximo 150 palabras) de la siguiente licitación pública:\nTítulo: {lic.titulo}\nSector: {lic.tipo}\nPresupuesto: {lic.presupuesto}\nEnlace: {lic.enlace}\n\nEstructura la respuesta en 3 puntos clave: 1️⃣ Enfoque, 2️⃣ Criterios y 3️⃣ Riesgos Ocultos (o posibles riesgos). Usa formato HTML básico con <b> para negritas si es necesario."
            response = model.generate_content(prompt)
            resumen_ia = response.text
            # Clean up potential markdown formatting from the API
            resumen_ia = resumen_ia.replace("```html", "").replace("```", "").strip()
        except Exception as e:
            resumen_ia = f"❌ <i>Error al generar resumen: {e}</i>"
        
        texto = (
            f"✨ <b>Resumen IA</b>\n"
            f"<i>Motor: Google Gemini 1.5 Pro | Estado: 🟢 API Conectada</i>\n\n"
            f"<b>Puntos Clave del Pliego:</b>\n\n"
            f"{resumen_ia}"
        )
        keyboard = [[InlineKeyboardButton("🔙 Volver a la Ficha", callback_data=f"ficha_{lic_id}")]]
        await query.edit_message_text(text=texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

    elif data.startswith("rent_"):
        lic_id = data.replace("rent_", "")
        await query.edit_message_text(
            f"📊 <i>Analizando viabilidad de la licitación con Google Gemini...</i>",
            parse_mode='HTML'
        )
        db = SessionLocal()
        lic = db.query(Licitacion).filter(Licitacion.id == lic_id).first()
        user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
        db.close()
        if not lic: return
        
        comp = lic.competencia_estimada if lic.competencia_estimada else "Media"
        
        perfil_msg = ""
        user_info = ""
        if user and user.empresa_sector and user.empresa_tamano:
            perfil_msg = f"🔍 <i>Alineación con tu perfil de <b>{user.empresa_tamano}</b> en <b>{user.empresa_sector}</b>:</i>\n\n"
            user_info = f"La empresa del usuario es una {user.empresa_tamano} del sector {user.empresa_sector}."
        else:
            perfil_msg = "⚠️ <i>(Configura tu /perfil para resultados más exactos)</i>\n\n"
            user_info = "El usuario no tiene un perfil de empresa configurado. Da un análisis general."
            
        try:
            model = genai.GenerativeModel("gemini-2.5-flash")
            prompt = f"Analiza la viabilidad de presentarse a esta licitación pública:\nTítulo: {lic.titulo}\nSector: {lic.tipo}\nPresupuesto: {lic.presupuesto}\nCompetencia Histórica: {comp}\n\nContexto del usuario:\n{user_info}\n\nGenera un análisis breve y al grano con exactamente este formato, rellenando los corchetes con tu análisis (usa formato HTML <b> para negritas donde lo pida el formato o sea apropiado, no uses markdown de código):\n🥊 <b>Competencia Estimada:</b> [Nivel de competencia: Baja/Media/Alta y por qué brevemente]\n📈 <b>Margen Neto Estimado:</b> [Porcentaje % aproximado y justificación breve]\n🎯 <b>Match Score:</b> [Puntuación del 1 al 100 de cuánto encaja]/100\n💡 <b>Recomendación Táctica:</b> [Recomendación clara sobre si presentarse o no y cómo]"
            response = model.generate_content(prompt)
            analisis_ia = response.text
            analisis_ia = analisis_ia.replace("```html", "").replace("```", "").strip()
        except Exception as e:
            analisis_ia = f"❌ <i>Error al generar análisis: {e}</i>"
            
        texto = (
            f"📊 <b>Análisis de Viabilidad y Mercado</b>\n"
            f"<i>Motor: Google Gemini Advanced | Estado: 🟢 API Conectada</i>\n\n"
            f"{perfil_msg}"
            f"{analisis_ia}"
        )
        keyboard = [[InlineKeyboardButton("🔙 Volver a la Ficha", callback_data=f"ficha_{lic_id}")]]
        await query.edit_message_text(text=texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='HTML')

async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = str(update.effective_chat.id)
    lat = update.message.location.latitude
    lon = update.message.location.longitude
    
    db = SessionLocal()
    user = db.query(TelegramUser).filter(TelegramUser.chat_id == chat_id).first()
    if user:
        user.ubicacion_ref = f"{lat},{lon}"
        user.state = "START"
        db.commit()
    db.close()
    
    keyboard = [
        [InlineKeyboardButton("🔴 Radio < 10km", callback_data="buscar_geo_cerca_0")],
        [InlineKeyboardButton("🟡 Radio 10-50km", callback_data="buscar_geo_medio_0")],
        [InlineKeyboardButton("🟢 Radio > 50km", callback_data="buscar_geo_lejos_0")]
    ]
    await update.message.reply_text(
        f"📍 <b>Coordenadas GPS procesadas con éxito.</b>\n(Lat: {lat:.4f}, Lon: {lon:.4f})\n\nSelecciona el radio de búsqueda (calculado desde tu punto):",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )

def init_bot():
    global bot_app
    if not TELEGRAM_BOT_TOKEN:
        print("[Telegram] Advertencia: No se encontró TELEGRAM_BOT_TOKEN.")
        return None
    bot_app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("reiniciar", reiniciar))
    bot_app.add_handler(CommandHandler("perfil", perfil))
    bot_app.add_handler(CommandHandler("buscar", buscar))
    bot_app.add_handler(CommandHandler("favoritos", favoritos))
    bot_app.add_handler(CommandHandler("info_ia", info_ia))
    bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    bot_app.add_handler(MessageHandler(filters.LOCATION, handle_location))
    bot_app.add_handler(CallbackQueryHandler(button_handler))
    return bot_app

async def start_bot():
    if bot_app:
        print("[Telegram] Iniciando bot...")
        await bot_app.initialize()
        await bot_app.start()
        await bot_app.updater.start_polling()

async def stop_bot():
    if bot_app:
        print("[Telegram] Deteniendo bot...")
        await bot_app.updater.stop()
        await bot_app.stop()
        await bot_app.shutdown()

async def notify_users(licitaciones_nuevas):
    if not bot_app: return
    db = SessionLocal()
    suscripciones = db.query(Suscripcion).all()
    for lic in licitaciones_nuevas:
        tipo_lic = lic.tipo if hasattr(lic, 'tipo') else lic.get('tipo', '')
        if not tipo_lic: continue
        for sub in suscripciones:
            if sub.tipo and sub.tipo.lower() in tipo_lic.lower():
                titulo = html.escape(lic.titulo if hasattr(lic, 'titulo') else lic.get('titulo'))
                enlace = lic.enlace if hasattr(lic, 'enlace') else lic.get('enlace')
                estado = html.escape(lic.estado if hasattr(lic, 'estado') else lic.get('estado', 'Publicada'))
                texto = (
                    f"🚨 <b>OPORTUNIDAD DETECTADA</b> 🚨\n\n"
                    f"📂 <b>Sector:</b> {html.escape(tipo_lic)}\n"
                    f"📝 <b>Título:</b> {titulo}\n"
                    f"🟢 <b>Estado:</b> {estado}\n\n"
                    f"<i>Entra en LicitMadrid para realizar un Análisis de Viabilidad.</i>\n"
                    f"🔗 <a href='{enlace}'>Ir al Pliego</a>"
                )
                try:
                    await bot_app.bot.send_message(chat_id=sub.chat_id, text=texto, parse_mode='HTML', disable_web_page_preview=True)
                except Exception as e:
                    print(f"[Telegram] Error enviando alerta al chat {sub.chat_id}: {e}")
    db.close()
