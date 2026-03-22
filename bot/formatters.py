import re

from bot.config import CURRENCIES, DEFAULT_CURRENCY


def escape_md(text: str) -> str:
    """Escapa caracteres especiales para MarkdownV2 de Telegram."""
    return re.sub(r"([_*\[\]()~`>#+\-=|{}.!])", r"\\\1", str(text))


def format_amount(amount: float, currency: str = DEFAULT_CURRENCY) -> str:
    cfg = CURRENCIES.get(currency, CURRENCIES[DEFAULT_CURRENCY])
    sym = cfg["symbol"]
    dec = cfg["decimals"]
    tsep = cfg["thousands_sep"]
    dsep = cfg["decimal_sep"]

    if dec == 0:
        raw = f"{sym}{int(amount):,}".replace(",", tsep)
    else:
        raw = f"{sym}{amount:,.{dec}f}"
        raw = raw.replace(",", "TSEP").replace(".", "DSEP")
        raw = raw.replace("TSEP", tsep).replace("DSEP", dsep)
    return escape_md(raw)


def format_transaction_confirmed(tx_type: str, amount: float, description: str, category: str, tx_id: int, currency: str = DEFAULT_CURRENCY) -> str:
    emoji = "\u2705" if tx_type == "ingreso" else "\U0001f4c9"
    tipo = "Ingreso" if tx_type == "ingreso" else "Gasto"
    return (
        f"{emoji} *{escape_md(tipo)} registrado*\n"
        f"\U0001f4b0 {format_amount(amount, currency)}\n"
        f"\U0001f4dd {escape_md(description)}\n"
        f"\U0001f3f7 {escape_md(category)}\n"
        f"\U0001f194 \\#{tx_id}"
    )


def format_transactions_list(transactions: list[dict], title: str, currency: str = DEFAULT_CURRENCY) -> str:
    if not transactions:
        return f"*{escape_md(title)}*\n\nNo hay transacciones registradas\\."

    from bot.db import get_summary

    summary = get_summary(0, transactions)
    lines = [f"*{escape_md(title)}*\n"]

    for t in transactions[:20]:
        emoji = "\u2705" if t["type"] == "ingreso" else "\U0001f534"
        lines.append(f"{emoji} {escape_md(t['description'])} \\- {format_amount(t['amount'], currency)}")

    lines.append("")
    lines.append(f"\U0001f4b8 Total gastos: *{format_amount(summary['total_gastos'], currency)}*")
    lines.append(f"\U0001f4b0 Total ingresos: *{format_amount(summary['total_ingresos'], currency)}*")
    lines.append(f"\U0001f4ca Balance: *{format_amount(summary['balance'], currency)}*")
    lines.append(f"\U0001f522 Transacciones: {summary['num_transacciones']}")

    return "\n".join(lines)


def format_categories(transactions: list[dict], currency: str = DEFAULT_CURRENCY) -> str:
    from bot.db import get_categories_breakdown

    breakdown = get_categories_breakdown(0, transactions)

    if not breakdown:
        return "*Categorias*\n\nNo hay gastos registrados\\."

    total = sum(c["total"] for c in breakdown)
    lines = ["*\U0001f4ca Gastos por categoria*\n"]

    for c in breakdown:
        pct = (c["total"] / total * 100) if total > 0 else 0
        bar_len = int(pct / 5)
        bar = "\u2588" * bar_len + "\u2591" * (20 - bar_len)
        lines.append(
            f"*{escape_md(c['category'].capitalize())}*\n"
            f"  {format_amount(c['total'], currency)} \\({escape_md(f'{pct:.0f}')}%\\) \\- {c['count']} txs\n"
            f"  `{bar}`"
        )

    return "\n".join(lines)


def format_recent_for_delete(transactions: list[dict], currency: str = DEFAULT_CURRENCY) -> str:
    if not transactions:
        return "No hay transacciones para eliminar\\."

    lines = ["*Ultimas transacciones:*\n"]
    for t in transactions:
        emoji = "\u2705" if t["type"] == "ingreso" else "\U0001f534"
        lines.append(f"{emoji} ID:{t['id']} \\- {escape_md(t['description'])} \\- {format_amount(t['amount'], currency)}")

    lines.append("\nEnvia `/eliminar <ID>` para borrar una\\.")
    return "\n".join(lines)


def format_debts(debts: list[dict], currency: str = DEFAULT_CURRENCY) -> str:
    if not debts:
        return "*Cuentas divididas*\n\nNo hay deudas pendientes\\. Todo al dia\\!"

    lines = ["*\U0001f4b3 Deudas pendientes*\n"]
    for d in debts:
        lines.append(
            f"\U0001f449 *{escape_md(d['member_name'])}* le debe "
            f"{format_amount(d['total_debt'], currency)} a *{escape_md(d['paid_by'])}*"
        )
    return "\n".join(lines)


def format_split_confirmed(description: str, total: float, paid_by: str, members: list[str], share: float, split_id: int, currency: str = DEFAULT_CURRENCY) -> str:
    member_list = ", ".join(members)
    return (
        f"\U0001f4b3 *Cuenta dividida creada*\n"
        f"\U0001f4dd {escape_md(description)}\n"
        f"\U0001f4b0 Total: {format_amount(total, currency)}\n"
        f"\U0001f464 Pago: *{escape_md(paid_by)}*\n"
        f"\U0001f465 Entre: {escape_md(member_list)}\n"
        f"\U0001f4b8 Cada uno: {format_amount(share, currency)}\n"
        f"\U0001f194 \\#{split_id}"
    )
