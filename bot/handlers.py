from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from bot import db, formatters, parser
from bot.config import CURRENCIES

BOT_COMMANDS = [
    BotCommand("start", "Iniciar el bot"),
    BotCommand("hoy", "Transacciones de hoy"),
    BotCommand("semana", "Resumen semanal"),
    BotCommand("mes", "Resumen mensual"),
    BotCommand("categorias", "Gastos por categoria"),
    BotCommand("eliminar", "Eliminar transaccion"),
    BotCommand("moneda", "Configurar moneda"),
    BotCommand("dividir", "Dividir cuenta"),
    BotCommand("deudas", "Ver deudas pendientes"),
    BotCommand("pagar", "Registrar pago de deuda"),
    BotCommand("ayuda", "Ver ayuda"),
]


def _main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("\U0001f4c5 Hoy", callback_data="cmd_hoy"),
            InlineKeyboardButton("\U0001f4c6 Semana", callback_data="cmd_semana"),
            InlineKeyboardButton("\U0001f4c5 Mes", callback_data="cmd_mes"),
        ],
        [
            InlineKeyboardButton("\U0001f4ca Categorias", callback_data="cmd_categorias"),
            InlineKeyboardButton("\U0001f4b3 Deudas", callback_data="cmd_deudas"),
        ],
        [
            InlineKeyboardButton("\U0001f4b1 Moneda", callback_data="cmd_moneda"),
            InlineKeyboardButton("\u2753 Ayuda", callback_data="cmd_ayuda"),
        ],
    ])


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "*\U0001f4b0 Bot de Finanzas Personales*\n\n"
        "Envia tus transacciones asi:\n"
        "  `almuerzo 15000`\n"
        "  `taxi 8000`\n"
        "  `ingreso salario 3500000`\n\n"
        "Usa los botones o escribe un comando\\:",
        parse_mode="MarkdownV2",
        reply_markup=_main_keyboard(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message or update.callback_query.message
    await msg.reply_text(
        "*\U0001f4b0 Bot de Finanzas Personales*\n\n"
        "Envia tus transacciones asi:\n"
        "  `almuerzo 15000`\n"
        "  `taxi 8000`\n"
        "  `ingreso salario 3500000`\n\n"
        "*Comandos:*\n"
        "/hoy \\- Transacciones de hoy\n"
        "/semana \\- Resumen semanal\n"
        "/mes \\- Resumen mensual\n"
        "/categorias \\- Gastos por categoria\n"
        "/eliminar \\- Eliminar transaccion\n"
        "/moneda \\- Configurar moneda\n"
        "/dividir \\- Dividir cuenta\n"
        "/deudas \\- Ver deudas pendientes\n"
        "/pagar \\- Registrar pago de deuda",
        parse_mode="MarkdownV2",
        reply_markup=_main_keyboard(),
    )


async def today_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    transactions = db.get_today(chat_id)
    text = formatters.format_transactions_list(transactions, "\U0001f4c5 Hoy", currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def week_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    transactions = db.get_week(chat_id)
    text = formatters.format_transactions_list(transactions, "\U0001f4c6 Esta semana", currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def month_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    transactions = db.get_month(chat_id)
    text = formatters.format_transactions_list(transactions, "\U0001f4c5 Este mes", currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def categories_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    transactions = db.get_month(chat_id)
    text = formatters.format_categories(transactions, currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def delete_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    if context.args:
        try:
            tx_id = int(context.args[0])
            success = db.delete_transaction(chat_id, tx_id)
            if success:
                await update.message.reply_text(f"\u2705 Transaccion #{tx_id} eliminada.")
            else:
                await update.message.reply_text(f"\u274c No se encontro la transaccion #{tx_id}.")
        except ValueError:
            await update.message.reply_text("\u274c Envia un ID valido: `/eliminar 5`", parse_mode="MarkdownV2")
        return

    transactions = db.get_last_n(chat_id, 10)
    text = formatters.format_recent_for_delete(transactions, currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


# ── Moneda ────────────────────────────────────────────────

async def currency_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    current = db.get_currency(chat_id)

    if not context.args:
        options = "\n".join(
            f"  `{code}` \\- {formatters.escape_md(cfg['name'])}"
            for code, cfg in CURRENCIES.items()
        )
        await update.message.reply_text(
            f"*Moneda actual:* `{current}`\n\n"
            f"Opciones disponibles:\n{options}\n\n"
            f"Usa: `/moneda COP` o `/moneda USD` o `/moneda MXN`",
            parse_mode="MarkdownV2",
        )
        return

    code = context.args[0].upper()
    if code not in CURRENCIES:
        await update.message.reply_text(
            f"\u274c Moneda no valida. Opciones: {', '.join(CURRENCIES.keys())}"
        )
        return

    db.set_currency(chat_id, code)
    name = CURRENCIES[code]["name"]
    await update.message.reply_text(f"\u2705 Moneda cambiada a {code} ({name})")


# ── Cuenta dividida ──────────────────────────────────────

async def split_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Uso: /dividir <monto> <quien_pago> <persona1> <persona2> ... <descripcion opcional>"""
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    args = context.args

    if not args or len(args) < 3:
        await update.message.reply_text(
            "*\U0001f4b3 Dividir cuenta*\n\n"
            "Uso:\n"
            "`/dividir 60000 Kevin Ana Luis cena`\n\n"
            "Esto divide \\$60\\.000 entre Kevin, Ana y Luis\\.\n"
            "El primero \\(Kevin\\) es quien pago\\.\n"
            "La ultima palabra es la descripcion\\.",
            parse_mode="MarkdownV2",
        )
        return

    try:
        total = parser._normalize_amount(args[0])
    except (ValueError, IndexError):
        await update.message.reply_text("\u274c El primer argumento debe ser el monto.")
        return

    if total <= 0:
        await update.message.reply_text("\u274c El monto debe ser mayor a 0.")
        return

    paid_by = args[1]
    remaining = args[2:]

    # Separar nombres de descripcion: los nombres empiezan con mayuscula
    members = [paid_by]
    description_parts = []
    for word in remaining:
        if word[0].isupper() and not description_parts:
            members.append(word)
        else:
            description_parts.append(word)

    if len(members) < 2:
        await update.message.reply_text("\u274c Necesitas al menos 2 personas para dividir.")
        return

    description = " ".join(description_parts) if description_parts else "cuenta dividida"
    share = round(total / len(members), 2)

    split_id = db.add_split(chat_id, description, total, paid_by, members)
    text = formatters.format_split_confirmed(description, total, paid_by, members, share, split_id, currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def debts_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    debts = db.get_debts(chat_id)
    text = formatters.format_debts(debts, currency)
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def pay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Uso: /pagar <deudor> <acreedor>"""
    if not context.args or len(context.args) < 2:
        await update.message.reply_text(
            "*Registrar pago*\n\n"
            "Uso: `/pagar Ana Kevin`\n"
            "Esto marca que Ana le pago a Kevin\\.",
            parse_mode="MarkdownV2",
        )
        return

    chat_id = update.effective_chat.id
    debtor = context.args[0]
    creditor = context.args[1]

    count = db.mark_paid(chat_id, debtor, creditor)
    if count > 0:
        await update.message.reply_text(
            f"\u2705 Listo! {debtor} le pago a {creditor}. ({count} deuda(s) saldada(s))"
        )
    else:
        await update.message.reply_text(
            f"\u274c No se encontraron deudas de {debtor} con {creditor}."
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if not text:
        return

    result = parser.parse(text)
    if result is None:
        await update.message.reply_text(
            "\u274c No entendi\\. Envia algo como:\n"
            "  `almuerzo 15000`\n"
            "  `ingreso salario 3500000`",
            parse_mode="MarkdownV2",
        )
        return

    chat_id = update.effective_chat.id
    currency = db.get_currency(chat_id)
    tx_id = db.add_transaction(chat_id, result)
    text = formatters.format_transaction_confirmed(
        result.type, result.amount, result.description, result.category, tx_id, currency
    )
    await update.message.reply_text(text, parse_mode="MarkdownV2")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat_id
    currency = db.get_currency(chat_id)
    data = query.data

    if data == "cmd_hoy":
        transactions = db.get_today(chat_id)
        text = formatters.format_transactions_list(transactions, "\U0001f4c5 Hoy", currency)
        await query.message.reply_text(text, parse_mode="MarkdownV2", reply_markup=_main_keyboard())

    elif data == "cmd_semana":
        transactions = db.get_week(chat_id)
        text = formatters.format_transactions_list(transactions, "\U0001f4c6 Esta semana", currency)
        await query.message.reply_text(text, parse_mode="MarkdownV2", reply_markup=_main_keyboard())

    elif data == "cmd_mes":
        transactions = db.get_month(chat_id)
        text = formatters.format_transactions_list(transactions, "\U0001f4c5 Este mes", currency)
        await query.message.reply_text(text, parse_mode="MarkdownV2", reply_markup=_main_keyboard())

    elif data == "cmd_categorias":
        transactions = db.get_month(chat_id)
        text = formatters.format_categories(transactions, currency)
        await query.message.reply_text(text, parse_mode="MarkdownV2", reply_markup=_main_keyboard())

    elif data == "cmd_deudas":
        debts = db.get_debts(chat_id)
        text = formatters.format_debts(debts, currency)
        await query.message.reply_text(text, parse_mode="MarkdownV2", reply_markup=_main_keyboard())

    elif data == "cmd_moneda":
        current = db.get_currency(chat_id)
        buttons = [
            [InlineKeyboardButton(
                f"{'> ' if code == current else ''}{code} - {cfg['name']}",
                callback_data=f"set_moneda_{code}"
            )]
            for code, cfg in CURRENCIES.items()
        ]
        buttons.append([InlineKeyboardButton("\U0001f519 Volver", callback_data="cmd_back")])
        await query.message.reply_text(
            f"*\U0001f4b1 Moneda actual:* `{current}`\n\nElige una moneda:",
            parse_mode="MarkdownV2",
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    elif data.startswith("set_moneda_"):
        code = data.replace("set_moneda_", "")
        if code in CURRENCIES:
            db.set_currency(chat_id, code)
            name = CURRENCIES[code]["name"]
            await query.message.reply_text(
                f"\u2705 Moneda cambiada a *{code}* \\({formatters.escape_md(name)}\\)",
                parse_mode="MarkdownV2",
                reply_markup=_main_keyboard(),
            )

    elif data == "cmd_ayuda":
        await help_cmd(update, context)

    elif data == "cmd_back":
        await query.message.reply_text(
            "\U0001f4b0 *Menu principal*",
            parse_mode="MarkdownV2",
            reply_markup=_main_keyboard(),
        )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    import logging
    logging.error("Error en el bot: %s", context.error)
    if isinstance(update, Update) and update.message:
        await update.message.reply_text("\u26a0\ufe0f Algo salio mal. Intenta de nuevo.")


async def post_init(app: Application):
    await app.bot.set_my_commands(BOT_COMMANDS)


def register_handlers(app: Application):
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("ayuda", help_cmd))
    app.add_handler(CommandHandler("hoy", today_cmd))
    app.add_handler(CommandHandler("semana", week_cmd))
    app.add_handler(CommandHandler("mes", month_cmd))
    app.add_handler(CommandHandler("resumen", month_cmd))
    app.add_handler(CommandHandler("categorias", categories_cmd))
    app.add_handler(CommandHandler("eliminar", delete_cmd))
    app.add_handler(CommandHandler("moneda", currency_cmd))
    app.add_handler(CommandHandler("dividir", split_cmd))
    app.add_handler(CommandHandler("deudas", debts_cmd))
    app.add_handler(CommandHandler("pagar", pay_cmd))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)
