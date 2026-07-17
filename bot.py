import os
import asyncio
import requests
import html
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ----- कॉन्फ़िगरेशन -----
BOT_TOKEN = os.environ.get('BOT_TOKEN')   # ⚠️ Render पर Environment Variable डालना
CHANNEL_USERNAME = "@lootjunctiontg"

# ----- API logic -----
def get_vehicle_info(vehicle_number):
    try:
        api_url = f'https://rohit-vehicle-deep-info.vercel.app/?chu={vehicle_number}'
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if isinstance(data, dict):
            data.pop('channel', None)
            data.pop('channel_link', None)
            data.pop('@froxtdevil', None)
            data.pop('developer', None)

            response_data = data.get('response', {})
            new_response = {}
            for key, value in data.items():
                if key != 'response':
                    new_response[key] = value
            new_response['response'] = response_data

            new_response['developer'] = '@RTOSEARCH_BOT'
            new_response['credit'] = 'RAHUL'
            return new_response
        else:
            return {'data': data, 'developer': '@RTOSEARCH_BOT', 'credit': 'RAHUL'}
    except Exception as e:
        return {'error': 'Failed to fetch vehicle information', 'message': str(e),
                'developer': '@RTOSEARCH_BOT', 'credit': 'RAHUL'}

# ----- चैनल चेक -----
async def is_user_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id
        chat_member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        status = chat_member.status
        if status in ['left', 'kicked']:
            return False
        return True
    except Exception:
        return False

# ----- फील्ड मैपिंग -----
FIELD_LABELS = {
    'regNo': '🚗 Reg. No.',
    'owner': '👤 Owner',
    'vehicle': '🚙 Vehicle',
    'manufacturer': '🏭 Manufacturer',
    'manufacturerYear': '📅 Manuf. Year',
    'fuelType': '⛽ Fuel Type',
    'cubicCapacity': '🔧 Capacity (CC)',
    'seatCapacity': '💺 Seats',
    'variant': '📌 Variant',
    'regDate': '📅 Reg. Date',
    'regAuthority': '🏛️ Reg. Authority',
    'rtoCode': '📍 RTO Code',
    'status': '📊 Status',
    'statusDesc': '📝 Status Desc',
    'insuranceCompanyName': '🏢 Insurance Co.',
    'insurancePolicyNumber': '📄 Policy No.',
    'insuranceUpto': '📆 Insurance Upto',
    'insuranceExpired': '⚠️ Expired?',
    'engine': '⚙️ Engine No.',
    'chassis': '🔩 Chassis No.',
    'vehicleClass': '📐 Vehicle Class',
    'vehicleAge': '📅 Vehicle Age',
    'puccNumber': '🟢 PUCC No.',
    'puccValidUpto': '📆 PUCC Valid Upto',
    'isCommercial': '🏢 Commercial',
    'financerName': '💰 Financer',
    'combindID': '🆔 Combo ID',
    'isActive': '✅ Active',
    'rtoName': '🏢 RTO Name',
    'rtoid': '🆔 RTO ID',
    'statename': '🗺️ State',
    'lmDate': '📅 Last Modified',
    'eDate': '📅 Entry Date',
    'manufacturerId': '🆔 Mfr ID',
    'vehicleId': '🆔 Vehicle ID',
    'rtoId': '🆔 RTO ID',
    'variantID': '🆔 Variant ID',
    'presentAddress': '📍 Present Addr',
    'permAddress': '📍 Permanent Addr',
    'pincode': '📮 Pincode',
    'ownerFatherName': '👨‍👦 Father\'s Name',
    'dataStatus': '📊 Data Status',
    'fuelId': '🆔 Fuel ID'
}

def get_readable_label(key):
    return FIELD_LABELS.get(key, html.escape(key).replace('_', ' ').title())

# ----- स्टाइलिश फॉर्मेटिंग -----
def format_stylish_response(result):
    if 'error' in result:
        return f"❌ <b>Error</b>: {html.escape(result['error'])}\n{html.escape(result.get('message', ''))}"

    lines = []
    resp = result.get('response', {})

    lines.append("🚗 <b>✨ VEHICLE INFORMATION ✨</b>")
    lines.append("═══════════════════════════════")
    lines.append("")

    basic_fields = ['regNo', 'owner', 'vehicle', 'manufacturer', 'manufacturerYear', 'fuelType', 'cubicCapacity', 'seatCapacity', 'variant']
    lines.append("📌 <b>BASIC DETAILS</b>")
    lines.append("───────────────────")
    for field in basic_fields:
        value = resp.get(field)
        if value:
            label = get_readable_label(field)
            lines.append(f"{label} : {html.escape(str(value))}")
    lines.append("")

    reg_fields = ['regDate', 'regAuthority', 'rtoCode', 'status', 'statusDesc']
    lines.append("📋 <b>REGISTRATION DETAILS</b>")
    lines.append("─────────────────────")
    for field in reg_fields:
        value = resp.get(field)
        if value:
            label = get_readable_label(field)
            lines.append(f"{label} : {html.escape(str(value))}")
    lines.append("")

    ins_fields = ['insuranceCompanyName', 'insurancePolicyNumber', 'insuranceUpto', 'insuranceExpired']
    lines.append("🛡️ <b>INSURANCE DETAILS</b>")
    lines.append("─────────────────────")
    for field in ins_fields:
        value = resp.get(field)
        if value:
            label = get_readable_label(field)
            lines.append(f"{label} : {html.escape(str(value))}")
    lines.append("")

    tech_fields = ['engine', 'chassis', 'vehicleClass', 'vehicleAge']
    lines.append("🔧 <b>TECHNICAL SPECS</b>")
    lines.append("─────────────────────")
    for field in tech_fields:
        value = resp.get(field)
        if value:
            label = get_readable_label(field)
            lines.append(f"{label} : {html.escape(str(value))}")
    lines.append("")

    other_fields = ['puccNumber', 'puccValidUpto', 'isCommercial', 'financerName']
    lines.append("📎 <b>OTHER DETAILS</b>")
    lines.append("─────────────────────")
    for field in other_fields:
        value = resp.get(field)
        if value:
            label = get_readable_label(field)
            lines.append(f"{label} : {html.escape(str(value))}")
    lines.append("")

    rto_data = resp.get('rtoData')
    if rto_data and isinstance(rto_data, dict):
        lines.append("🏢 <b>RTO OFFICE DETAILS</b>")
        lines.append("─────────────────────")
        for k, v in rto_data.items():
            if v:
                label = get_readable_label(k)
                lines.append(f"{label} : {html.escape(str(v))}")
        lines.append("")

    all_used = set(basic_fields + reg_fields + ins_fields + tech_fields + other_fields)
    extra = {k: v for k, v in resp.items() if k not in all_used and v and k != 'rtoData'}
    if extra:
        lines.append("📌 <b>EXTRA INFO</b>")
        lines.append("─────────────────────")
        for k, v in extra.items():
            label = get_readable_label(k)
            lines.append(f"{label} : {html.escape(str(v))}")
        lines.append("")

    lines.append("═══════════════════════════════")
    lines.append(f"👨‍💻 <b>Developer</b> : {html.escape(result.get('developer', ''))}")
    lines.append(f"🙏 <b>Credit</b> : {html.escape(result.get('credit', ''))}")
    lines.append("═══════════════════════════════")

    return "\n".join(lines)

# ----- हैंडलर -----
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_user_member(update, context):
        await update.message.reply_text(
            f"⚠️ <b>चैनल जॉइन करना अनिवार्य है!</b>\n\n"
            f"इस बॉट का उपयोग करने के लिए आपको पहले हमारा Telegram चैनल जॉइन करना होगा:\n"
            f"👉 {CHANNEL_USERNAME}\n\n"
            f"जॉइन करने के बाद <b>/start</b> दोबारा भेजें।",
            parse_mode='HTML'
        )
        return

    await update.message.reply_text(
        "🚗 *✨ Vehicle Info Bot ✨*\n\n"
        "मुझे वाहन नंबर भेजें, जैसे: `MH12AB1234`",
        parse_mode='Markdown'
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_user_member(update, context):
        await update.message.reply_text(
            f"⚠️ <b>चैनल जॉइन करना अनिवार्य है!</b>\n\n"
            f"इस बॉट का उपयोग करने के लिए आपको पहले हमारा Telegram चैनल जॉइन करना होगा:\n"
            f"👉 {CHANNEL_USERNAME}\n\n"
            f"जॉइन करने के बाद फिर से प्रयास करें।",
            parse_mode='HTML'
        )
        return

    user_text = update.message.text.strip()
    if not user_text:
        await update.message.reply_text("❌ कृपया एक वैध वाहन नंबर भेजें।")
        return

    await update.message.reply_text("⏳ जानकारी लाई जा रही है... कृपया प्रतीक्षा करें।")

    result = await asyncio.to_thread(get_vehicle_info, user_text)
    reply = format_stylish_response(result)

    if len(reply) > 4096:
        for i in range(0, len(reply), 4096):
            await update.message.reply_text(reply[i:i+4096], parse_mode='HTML')
    else:
        await update.message.reply_text(reply, parse_mode='HTML')

# ----- मुख्य -----
def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN environment variable not set!")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🤖 बॉट चालू है... (चैनल ज्वाइन अनिवार्य)")
    app.run_polling()

if __name__ == '__main__':
    main()