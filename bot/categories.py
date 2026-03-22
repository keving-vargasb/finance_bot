CATEGORY_KEYWORDS = {
    "alimentacion": [
        "almuerzo", "cena", "desayuno", "comida", "restaurante", "mercado",
        "supermercado", "frutas", "verduras", "carne", "pollo", "arroz",
        "pan", "leche", "huevos", "snack", "merienda", "cafeteria", "cafe",
        "domicilio", "rappi", "ifood", "didi food", "uber eats", "pizza",
        "hamburguesa", "sushi", "helado", "galletas", "cereal", "yogurt",
        "queso", "jamon", "atun", "pasta", "aceite", "azucar", "sal",
        "agua botella", "jugo", "gaseosa", "cerveza tienda",
    ],
    "transporte": [
        "taxi", "uber", "didi", "bus", "gasolina", "tanqueo", "parqueadero",
        "peaje", "metro", "transmilenio", "moto", "bicicleta", "indriver",
        "beat", "cabify", "soat", "tecnicomecanica", "lavadero", "llantas",
        "aceite carro", "mecanico", "revision", "multa", "comparendo",
    ],
    "servicios": [
        "luz", "agua", "gas", "internet", "celular", "telefono", "energia",
        "acueducto", "basura", "aseo", "tv cable", "streaming", "nube",
        "icloud", "google one", "plan datos",
    ],
    "salud": [
        "medicina", "farmacia", "medico", "doctor", "cita", "eps",
        "drogueria", "pastillas", "examen", "laboratorio", "hospital",
        "clinica", "dentista", "odontologo", "lentes", "optica",
        "terapia", "psicologo", "vitaminas", "vacuna", "urgencias",
        "cirugia", "ortodoncia", "dermatolog",
    ],
    "entretenimiento": [
        "cine", "netflix", "spotify", "bar", "cerveza", "trago", "fiesta",
        "concierto", "teatro", "juego", "videojuego", "steam", "suscripcion",
        "youtube", "disney", "hbo", "amazon", "prime", "karaoke", "boliche",
        "billar", "escape room", "parque", "museo", "zoo", "discoteca",
        "club", "cover", "entrada",
    ],
    "hogar": [
        "arriendo", "alquiler", "renta", "mueble", "decoracion", "reparacion",
        "plomero", "electricista", "pintura", "administracion", "limpieza",
        "detergente", "escoba", "lavadora", "nevera", "estufa", "colchon",
        "sabanas", "toallas", "bombillo", "cortinas", "tapete",
    ],
    "educacion": [
        "libro", "curso", "universidad", "colegio", "matricula", "seminario",
        "taller", "capacitacion", "udemy", "platzi", "coursera", "duolingo",
        "cuaderno", "utiles", "impresion", "copias", "certificado",
    ],
    "personal": [
        "ropa", "barberia", "peluqueria", "zapatos", "gimnasio", "gym",
        "crema", "shampoo", "perfume", "regalo", "maquillaje", "skincare",
        "uñas", "spa", "masaje", "lentes sol", "reloj", "joyeria",
        "accesorios", "tatoo", "corte",
    ],
    "financiero": [
        "cuota", "credito", "prestamo", "banco", "transferencia", "comision",
        "interes", "seguro", "ahorro", "inversion", "tarjeta", "hipoteca",
        "impuesto", "iva", "retencion", "declaracion", "contabilidad",
    ],
    "mascotas": [
        "veterinario", "perro", "gato", "mascota", "concentrado",
        "peluqueria mascota", "vacuna mascota", "arena gato", "correa",
        "juguete mascota",
    ],
    "tecnologia": [
        "celular", "computador", "portatil", "laptop", "tablet", "ipad",
        "audifonos", "cargador", "cable", "mouse", "teclado", "monitor",
        "usb", "disco duro", "memoria", "app", "software", "dominio",
        "hosting", "vpn",
    ],
    "viajes": [
        "vuelo", "avion", "hotel", "hostal", "airbnb", "maleta", "pasaporte",
        "visa", "excursion", "tour", "souvenir", "equipaje", "bus intermunicipal",
        "tren", "crucero",
    ],
    "ingresos": [
        "salario", "sueldo", "freelance", "pago", "honorarios", "prima",
        "bonificacion", "dividendo", "rendimiento", "devolucion", "reembolso",
        "venta", "comision recibida", "neto", "propina", "beca", "subsidio",
        "arriendo cobrado", "pension",
    ],
}

DEFAULT_CATEGORY = "otros"


def guess_category(description: str) -> str:
    description_lower = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in description_lower:
                return category
    return DEFAULT_CATEGORY
