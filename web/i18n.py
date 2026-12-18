"""Lightweight EN/ES UI strings (no Flask-Babel dependency)."""

from flask import session, request

SUPPORTED_LANGS = ("en", "es")
DEFAULT_LANG = "en"

TRANSLATIONS = {
    "nav.home": {"en": "Home", "es": "Inicio"},
    "nav.about": {"en": "About", "es": "Acerca de"},
    "nav.actions": {"en": "What can you do?", "es": "¿Qué puedes hacer?"},
    "nav.register": {"en": "Register a product", "es": "Registrar un producto"},
    "nav.search": {"en": "Query products", "es": "Consultar productos"},
    "nav.login": {"en": "Log in", "es": "Iniciar sesión"},
    "nav.register_account": {"en": "Create account", "es": "Crear cuenta"},
    "nav.logout": {"en": "Log out", "es": "Cerrar sesión"},
    "nav.hello": {"en": "Hello, {name}!", "es": "Hola, {name}!"},
    "home.welcome": {
        "en": "Welcome to UniMaaS Digital Product Passport",
        "es": "Bienvenido al Pasaporte Digital de Producto UniMaaS",
    },
    "home.subtitle": {
        "en": "Register, search and update product passports across UniMaaS pilots.",
        "es": "Registra, consulta y actualiza pasaportes de producto de los pilotos UniMaaS.",
    },
    "home.cta_register": {"en": "Register a product", "es": "Registrar un producto"},
    "home.cta_search": {"en": "Search products", "es": "Buscar productos"},
    "home.cta_login": {"en": "Log in to continue", "es": "Inicia sesión para continuar"},
    "search.title": {"en": "Search products", "es": "Buscar productos"},
    "search.subtitle": {
        "en": "Filter products by Product Model and optionally refine with free text.",
        "es": "Filtra por modelo de producto y, si quieres, refina con texto libre.",
    },
    "search.model": {"en": "Product Model", "es": "Modelo de producto"},
    "search.all_models": {"en": "All models", "es": "Todos los modelos"},
    "search.text": {"en": "Text filter", "es": "Filtro de texto"},
    "search.placeholder": {
        "en": "ID, plate, batch, location, status...",
        "es": "ID, matrícula, lote, ubicación, estado...",
    },
    "search.button": {"en": "Search", "es": "Buscar"},
    "search.cleanup": {"en": "Clean legacy", "es": "Limpiar legado"},
    "search.found": {"en": "{count} products found", "es": "{count} productos encontrados"},
    "search.empty_title": {"en": "No products found", "es": "No se encontraron productos"},
    "search.empty_body": {
        "en": "Try another model or remove part of the text filter.",
        "es": "Prueba otro modelo o quita parte del filtro de texto.",
    },
    "search.prev": {"en": "Previous", "es": "Anterior"},
    "search.next": {"en": "Next", "es": "Siguiente"},
    "search.page": {"en": "Page {page} of {pages}", "es": "Página {page} de {pages}"},
    "sync.orion": {"en": "Saved in Orion-LD", "es": "Guardado en Orion-LD"},
    "sync.synced": {"en": "Stored on blockchain", "es": "Almacenado en blockchain"},
    "sync.pending": {
        "en": "Blockchain storage pending",
        "es": "Almacenamiento blockchain pendiente",
    },
    "sync.error": {"en": "Blockchain check failed", "es": "Fallo al consultar blockchain"},
    "sync.unavailable": {
        "en": "Blockchain API unavailable",
        "es": "API blockchain no disponible",
    },
    "detail.back": {"en": "Back to search", "es": "Volver a la búsqueda"},
    "detail.edit": {"en": "Edit Product", "es": "Editar producto"},
    "detail.sync_title": {"en": "Persistence", "es": "Persistencia"},
    "footer.developed": {"en": "Developed by", "es": "Desarrollado por"},
}


def get_locale():
    lang = (session.get("lang") or DEFAULT_LANG).lower()
    return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG


def translate(key, **kwargs):
    entry = TRANSLATIONS.get(key) or {}
    text = entry.get(get_locale()) or entry.get(DEFAULT_LANG) or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text


def set_locale(lang):
    lang = (lang or "").lower()
    if lang in SUPPORTED_LANGS:
        session["lang"] = lang
        session.modified = True
    return get_locale()


def safe_redirect_target(fallback="/home"):
    target = request.args.get("next") or fallback
    if not target.startswith("/") or target.startswith("//") or target.startswith("/lang/"):
        return fallback
    return target
