# 5458.6: nuqtatech.uz tashqi kuzatuvi — GitHub Actions'da yuradi (kompyuter o'chiq bo'lsa ham).
# Holat — holat.json (repoga yoziladi). N marta ketma-ket yiqilsa — bitta signal; tiklansa — bitta «✅ tiklandi».
# Sozlama: sozlama.json (manzillar, N); oraliq — .github/workflows/kuzatuv.yml cron (sukut 10 daqiqa);
# kimga — secret TG_CHAT (sukut Owner chati), bot — secret TG_TOKEN (Boss bot).
# Sinov: SOXTA=1 — mavjud bo'lmagan sahifa, SOXTA=2 — asl manzillar; holat alohida (holat-sinov.json).
import json, os, time, urllib.request, urllib.parse, datetime

BU = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(BU, 'sozlama.json'), encoding='utf-8'))
SOXTA = os.environ.get('SOXTA', '0')   # 1 — soxta manzil, 2 — asl manzil; ikkalasi ham sinov holatida
if SOXTA == '1':
    S['tekshiruvlar'] = [{'manzil': 'https://nuqtatech.uz/yoq-sahifa-5458-sinov.json', 'kutilgan': '"listings":[{'}]
HF = os.path.join(BU, 'holat-sinov.json' if SOXTA in ('1', '2') else 'holat.json')

def ol(t):
    try:
        so = urllib.request.Request(t['manzil'], headers={'User-Agent': 'nuqtatech-kuzatuv'})
        with urllib.request.urlopen(so, timeout=S.get('kutish_soniya', 30)) as r:
            matn = r.read().decode('utf-8', 'replace')
            if r.status != 200: return f'{r.status}'
            return None if t['kutilgan'] in matn else 'matn yo\'q'
    except urllib.error.HTTPError as e: return f'{e.code}'
    except Exception as e: return type(e).__name__

def yubor(matn):
    tok, chat = os.environ.get('TG_TOKEN'), os.environ.get('TG_CHAT')
    if not tok or not chat: print('TG yo\'q:', matn); return
    d = urllib.parse.urlencode({'chat_id': chat, 'text': matn, 'disable_web_page_preview': 'true'}).encode()
    with urllib.request.urlopen(f'https://api.telegram.org/bot{tok}/sendMessage', d, timeout=30) as r:
        print('yuborildi, message_id', json.load(r)['result']['message_id'])

try: h = json.load(open(HF, encoding='utf-8'))
except Exception: h = {}
h.setdefault('xato', 0); h.setdefault('signal', False)

xatolar = []
for t in S['tekshiruvlar']:
    x = ol(t)
    if x:  # bir martalik uzilish signal bermasin — 20 s dan keyin yana bir urinish
        time.sleep(20); x = ol(t)
    if x: xatolar.append(f"{urllib.parse.urlsplit(t['manzil']).path or '/'} — {x}")
print('xatolar:', xatolar or 'yo\'q')

if xatolar:
    h['xato'] += 1
    if h['xato'] >= S.get('ketma_ket_xato', 2) and not h['signal']:
        yubor('🔴 nuqtatech.uz ishlamayapti\n' + '\n'.join(xatolar)); h['signal'] = True
else:
    if h['signal']: yubor('✅ nuqtatech.uz tiklandi')
    h['xato'], h['signal'] = 0, False
# oyda bir marta yoziladi — repo 60 kun «faolsiz» bo'lib cron o'chmasin
h['oy'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m')
json.dump(h, open(HF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
