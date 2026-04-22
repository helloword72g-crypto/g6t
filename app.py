import os, uuid, json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
CORS(app)

BASE      = os.path.dirname(__file__)
UPLOAD_DIR = os.path.join(BASE, 'uploads')
DATA_FILE  = os.path.join(BASE, 'data', 'products.json')
SETS_FILE  = os.path.join(BASE, 'data', 'settings.json')
STATIC_DIR = os.path.join(BASE, 'static')

for d in [UPLOAD_DIR+'/images', UPLOAD_DIR+'/videos', os.path.join(BASE,'data'), STATIC_DIR]:
    os.makedirs(d, exist_ok=True)

app.config['MAX_CONTENT_LENGTH'] = 150 * 1024 * 1024

SEED_PRODUCTS = [
  {"id":1,"game":"freefire","type":"id","title":"Elite FF MAX – Diamond Rank","price":1499,"originalPrice":2200,"level":"72","rank":"Diamond III","skins":"84","elitePass":True,"seller":"xRaider99","sellerRating":"4.8","views":312,"badge":"HOT","images":[],"videoUrl":"","telegramVideo":"","tags":"Elite Pass,Diamond,84 Skins","description":"Full account with 84 rare skins, Diamond III rank, 12 elite passes, and exclusive Cobra bundle. Linked email available.","status":"active","featured":True,"server":"India","uid":"123456789","createdAt":"2025-01-01"},
  {"id":2,"game":"freefire","type":"id","title":"Heroic FF MAX – Skyler + Chrono","price":2999,"originalPrice":4500,"level":"80","rank":"Heroic","skins":"130","elitePass":True,"seller":"NeonBlazer","sellerRating":"4.9","views":541,"badge":"FEATURED","images":[],"videoUrl":"","telegramVideo":"","tags":"Heroic,Chrono,Skyler","description":"Max level with Chrono & Skyler fully upgraded, 130+ skins, Heroic rank, 3-year-old account.","status":"active","featured":True,"server":"India","uid":"987654321","createdAt":"2025-01-02"},
  {"id":3,"game":"bgmi","type":"id","title":"BGMI Conqueror – M416 Glacier","price":3499,"originalPrice":5000,"level":"65","rank":"Conqueror","skins":"60","elitePass":False,"seller":"ProSniperIN","sellerRating":"4.7","views":290,"badge":"RARE","images":[],"videoUrl":"","telegramVideo":"","tags":"Conqueror,M416 Glacier,RP","description":"Season conqueror, M416 Glacier permanent, Kar98k Dragon, 3000+ UC spent.","status":"active","featured":True,"server":"India","uid":"456789123","createdAt":"2025-01-03"},
  {"id":4,"game":"bgmi","type":"id","title":"BGMI Ace – Dual Pan + BGS Outfit","price":1899,"originalPrice":2800,"level":"58","rank":"Ace","skins":"42","elitePass":True,"seller":"ShadowGrip","sellerRating":"4.5","views":178,"badge":"","images":[],"videoUrl":"","telegramVideo":"","tags":"Ace,Dual Pan,BGS","description":"Ace rank, Dual Pan permanent, BGS outfit sets, 42 gun skins.","status":"active","featured":False,"server":"India","uid":"","createdAt":"2025-01-04"},
  {"id":5,"game":"freefire","type":"file","title":"FF MAX OB47 High FPS Config","price":199,"originalPrice":399,"level":"","rank":"","skins":"","elitePass":False,"seller":"ConfigKing","sellerRating":"4.6","views":820,"badge":"NEW","images":[],"videoUrl":"","telegramVideo":"","tags":"Config,OB47,High FPS","description":"Latest OB47 config for 90Hz + high FPS on low-end phones.","status":"active","featured":False,"server":"","uid":"","createdAt":"2025-01-05"},
  {"id":6,"game":"bgmi","type":"file","title":"BGMI No Recoil Sensitivity Pack","price":149,"originalPrice":299,"level":"","rank":"","skins":"","elitePass":False,"seller":"SenseiPro","sellerRating":"4.4","views":1240,"badge":"TRENDING","images":[],"videoUrl":"","telegramVideo":"","tags":"Sensitivity,No Recoil,Gyro","description":"Best sensitivity config for zero recoil. Claw & thumbs both.","status":"active","featured":False,"server":"","uid":"","createdAt":"2025-01-06"},
]
SEED_SETTINGS = {"siteName":"GameVault Pro","ticker":"🔥 New accounts daily · 🔒 Escrow Protected · ⚡ Fast Delivery","heroSubtitle":"India's #1 marketplace for FF MAX & BGMI","footerTagline":"Trusted by 12,000+ gamers","telegramSupport":"","whatsapp":"","upiId":"","usdtWallet":""}

def load_products():
    if not os.path.exists(DATA_FILE):
        save_products(SEED_PRODUCTS); return SEED_PRODUCTS
    with open(DATA_FILE) as f: return json.load(f)

def save_products(p):
    with open(DATA_FILE,'w') as f: json.dump(p, f, indent=2)

def load_settings():
    if not os.path.exists(SETS_FILE):
        save_settings(SEED_SETTINGS); return SEED_SETTINGS
    with open(SETS_FILE) as f: return json.load(f)

def save_settings(s):
    with open(SETS_FILE,'w') as f: json.dump(s, f, indent=2)

def allowed(filename, exts):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in exts

def base_url():
    return request.host_url.rstrip('/')

# ── PRODUCTS ──────────────────────────────────────────────────────────────────
@app.route('/api/products', methods=['GET'])
def get_products():
    prods  = load_products()
    status = request.args.get('status','active')
    game   = request.args.get('game')
    ptype  = request.args.get('type')
    q      = request.args.get('q','').lower()
    if status != 'all': prods = [p for p in prods if p.get('status')==status]
    if game:   prods = [p for p in prods if p.get('game')==game]
    if ptype:  prods = [p for p in prods if p.get('type')==ptype]
    if q:      prods = [p for p in prods if q in p.get('title','').lower()]
    return jsonify({"success":True,"products":prods,"total":len(prods)})

@app.route('/api/products/<int:pid>', methods=['GET'])
def get_product(pid):
    p = next((x for x in load_products() if x['id']==pid), None)
    if not p: return jsonify({"success":False,"error":"Not found"}), 404
    return jsonify({"success":True,"product":p})

@app.route('/api/products', methods=['POST'])
def create_product():
    d = request.get_json()
    prods = load_products()
    new_id = max((p['id'] for p in prods), default=0) + 1
    p = {"id":new_id,"game":d.get('game','freefire'),"type":d.get('type','id'),"title":d.get('title',''),"price":int(d.get('price',0)),"originalPrice":int(d.get('originalPrice',0)),"level":d.get('level',''),"rank":d.get('rank',''),"skins":d.get('skins',''),"elitePass":d.get('elitePass',False),"seller":d.get('seller',''),"sellerRating":d.get('sellerRating','4.5'),"views":int(d.get('views',0)),"badge":d.get('badge',''),"images":d.get('images',[]),"videoUrl":d.get('videoUrl',''),"telegramVideo":d.get('telegramVideo',''),"tags":d.get('tags',''),"description":d.get('description',''),"status":d.get('status','active'),"featured":d.get('featured',False),"server":d.get('server',''),"uid":d.get('uid',''),"createdAt":datetime.now().strftime('%Y-%m-%d')}
    prods.append(p); save_products(prods)
    return jsonify({"success":True,"product":p}), 201

@app.route('/api/products/<int:pid>', methods=['PUT'])
def update_product(pid):
    d = request.get_json(); prods = load_products()
    idx = next((i for i,p in enumerate(prods) if p['id']==pid), None)
    if idx is None: return jsonify({"success":False,"error":"Not found"}), 404
    prods[idx].update({"game":d.get('game',prods[idx]['game']),"type":d.get('type',prods[idx]['type']),"title":d.get('title',prods[idx]['title']),"price":int(d.get('price',prods[idx]['price'])),"originalPrice":int(d.get('originalPrice',prods[idx]['originalPrice'])),"level":d.get('level',prods[idx].get('level','')),"rank":d.get('rank',prods[idx].get('rank','')),"skins":d.get('skins',prods[idx].get('skins','')),"elitePass":d.get('elitePass',prods[idx].get('elitePass',False)),"seller":d.get('seller',prods[idx].get('seller','')),"sellerRating":d.get('sellerRating',prods[idx].get('sellerRating','4.5')),"views":int(d.get('views',prods[idx].get('views',0))),"badge":d.get('badge',prods[idx].get('badge','')),"images":d.get('images',prods[idx].get('images',[])),"videoUrl":d.get('videoUrl',prods[idx].get('videoUrl','')),"telegramVideo":d.get('telegramVideo',prods[idx].get('telegramVideo','')),"tags":d.get('tags',prods[idx].get('tags','')),"description":d.get('description',prods[idx]['description']),"status":d.get('status',prods[idx]['status']),"featured":d.get('featured',prods[idx]['featured']),"server":d.get('server',prods[idx].get('server','')),"uid":d.get('uid',prods[idx].get('uid',''))})
    save_products(prods)
    return jsonify({"success":True,"product":prods[idx]})

@app.route('/api/products/<int:pid>', methods=['DELETE'])
def delete_product(pid):
    prods = [p for p in load_products() if p['id']!=pid]
    save_products(prods)
    return jsonify({"success":True})

# ── UPLOADS ───────────────────────────────────────────────────────────────────
@app.route('/api/upload/image', methods=['POST'])
def upload_image():
    if 'file' not in request.files: return jsonify({"success":False,"error":"No file"}), 400
    f = request.files['file']
    if not allowed(f.filename, {'png','jpg','jpeg','gif','webp'}): return jsonify({"success":False,"error":"Invalid type"}), 400
    ext = f.filename.rsplit('.',1)[1].lower()
    fn  = f"{uuid.uuid4().hex}.{ext}"
    f.save(os.path.join(UPLOAD_DIR,'images',fn))
    return jsonify({"success":True,"url":f"{base_url()}/uploads/images/{fn}","filename":fn})

@app.route('/api/upload/video', methods=['POST'])
def upload_video():
    if 'file' not in request.files: return jsonify({"success":False,"error":"No file"}), 400
    f = request.files['file']
    if not allowed(f.filename, {'mp4','mov','avi','mkv','webm'}): return jsonify({"success":False,"error":"Invalid type"}), 400
    ext = f.filename.rsplit('.',1)[1].lower()
    fn  = f"{uuid.uuid4().hex}.{ext}"
    f.save(os.path.join(UPLOAD_DIR,'videos',fn))
    return jsonify({"success":True,"url":f"{base_url()}/uploads/videos/{fn}","filename":fn})

@app.route('/api/upload/delete', methods=['POST'])
def delete_upload():
    d  = request.get_json()
    fn = secure_filename(d.get('filename',''))
    folder = d.get('folder','images')
    if fn:
        fp = os.path.join(UPLOAD_DIR, folder, fn)
        if os.path.exists(fp): os.remove(fp)
    return jsonify({"success":True})

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)

# ── SETTINGS ──────────────────────────────────────────────────────────────────
@app.route('/api/settings', methods=['GET'])
def get_settings():
    return jsonify({"success":True,"settings":load_settings()})

@app.route('/api/settings', methods=['PUT'])
def update_settings():
    s = load_settings(); s.update(request.get_json()); save_settings(s)
    return jsonify({"success":True,"settings":s})

# ── STATS ─────────────────────────────────────────────────────────────────────
@app.route('/api/stats')
def get_stats():
    p = load_products()
    return jsonify({"success":True,"stats":{"total":len(p),"active":sum(1 for x in p if x.get('status')=='active'),"featured":sum(1 for x in p if x.get('featured')),"freefire":sum(1 for x in p if x.get('game')=='freefire'),"bgmi":sum(1 for x in p if x.get('game')=='bgmi'),"sold":sum(1 for x in p if x.get('status')=='sold')}})

# ── SERVE FRONTEND ────────────────────────────────────────────────────────────
@app.route('/', defaults={'path':''})
@app.route('/<path:path>')
def serve_static(path):
    if path and os.path.exists(os.path.join(STATIC_DIR, path)):
        return send_from_directory(STATIC_DIR, path)
    return send_from_directory(STATIC_DIR, 'index.html')

@app.route('/health')
def health():
    return jsonify({"status":"ok"})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
