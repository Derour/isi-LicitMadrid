import uuid, random
from datetime import date, timedelta
from database import SessionLocal, Licitacion

db = SessionLocal()
hoy = date.today()

titulos = [
    'Renovación del asfaltado en Paseo de la Castellana',
    'Suministro de material médico para Hospital La Paz',
    'Servicio de mantenimiento de trenes de Metro de Madrid',
    'Obras de mejora en colegios públicos del Distrito Sur',
    'Suministro de vehículos eléctricos para limpieza urbana',
    'Contrato de servicios de consultoría informática para la Consejería de Sanidad',
    'Instalación de paneles solares en edificios públicos de la CAM',
    'Servicio de seguridad para instalaciones deportivas municipales',
    'Suministro de mobiliario de oficina para la Asamblea de Madrid',
    'Mantenimiento de jardines y parques del centro de Madrid',
    'Renovación del alumbrado público a tecnología LED',
    'Servicio de catering para centros de día de mayores',
    'Obras de accesibilidad en estaciones de cercanías',
    'Suministro de licencias de software para la administración pública',
    'Campaña de concienciación sobre reciclaje en la Comunidad',
    'Servicio de grúa municipal y gestión de depósitos',
    'Mantenimiento de sistemas de climatización en hospitales',
    'Obras de construcción del nuevo centro de salud en Vallecas',
    'Suministro de uniformes para Policía Municipal',
    'Servicio de limpieza viaria en el Distrito Retiro',
    'Contrato de auditoría energética para edificios públicos',
    'Desarrollo de aplicación móvil para turismo en Madrid',
    'Suministro de reactivos para laboratorios clínicos',
    'Obras de remodelación de la Plaza Mayor',
    'Mantenimiento de la red de semáforos de la ciudad'
]

descripciones = [
    'Licitación para el mantenimiento y suministro de material. Presupuesto estimado: 150.000 euros.',
    'Contrato plurianual para garantizar la operatividad de los servicios. Financiación europea.',
    'Procedimiento abierto para la contratación del servicio integral. Criterios de sostenibilidad.',
    'Acuerdo marco para la selección de proveedores de la administración. Duración de 2 años.',
    'Proyecto de renovación de infraestructuras públicas. Plazo de ejecución: 12 meses.'
]

tipos = ['Obras', 'Servicios', 'Suministros']

for i in range(106, 131):
    lic = Licitacion(
        id=f'MAD-C-2026-{i}',
        titulo=titulos[i - 106],
        enlace=f'https://contratacion.madrid.es/en-licitacion/MAD-C-2026-{i}',
        fecha_publicacion=(hoy - timedelta(days=random.randint(0, 15))).strftime("%a, %d %b %Y 09:00:00 +0100"),
        descripcion=random.choice(descripciones),
        tipo=random.choice(tipos),
        fecha_expiracion_dt=hoy + timedelta(days=30)
    )
    if not db.query(Licitacion).filter_by(id=lic.id).first():
        db.add(lic)

db.commit()
print('25 licitaciones de Madrid insertadas en la base de datos.')
