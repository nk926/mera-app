from flask import Flask, request, send_from_directory, redirect
import urllib.parse, urllib.request, json, os, re
app = Flask(__name__)
os.makedirs('uploads', exist_ok=True)
os.makedirs('reels_upload', exist_ok=True)
os.makedirs('posters', exist_ok=True)
def load_file(f, d):
    if os.path.exists(f):
        try: return json.load(open(f))
        except: return d
    return d
def save_file(f,d): json.dump(d, open(f,'w'))
uploaded = load_file('my_uploads.json', [])
reels_up = load_file('my_reels.json', [])
if isinstance(uploaded, dict): uploaded=[]
if isinstance(reels_up, dict): reels_up=[]
poster_map = load_file('poster_map.json', {})
if isinstance(poster_map, list): poster_map={}
poster_cache = load_file('poster_cache.json', {})
if isinstance(poster_cache, list): poster_cache={}

def clean(name):
    n = re.sub(r'\(.*?\)','', name).strip()
    n = re.sub(r'\s*-\s*Part.*','', n).strip()
    return n

NEWS = {
"indian": ["Chhaava","Sikandar","Jaat","Raid 2","Housefull 5","War 2","Dhurandhar","Fighter","Singham Again","Bhool Bhulaiyaa 3","Stree 2","Jawan","Animal","Don 3"],
"south": ["Pushpa 2","Kalki 2898 AD","Devara","Coolie","Kantara Chapter 1","Pushpa 3","RRR 2","KGF 3","Jailer 2","Salaar 2"],
"horror_indian": ["Stree 2","Munjya","Shaitaan","Bhool Bhulaiyaa 3","Bhediya 2","Stree 3","Tumbbad 2","Chhorii 2","Maa"],
"serial": ["Anupamaa","Taarak Mehta Ka Ooltah Chashmah","Bhabhi Ji Ghar Par Hai","Naagin 7"],
"webseries": ["Mirzapur 3","Panchayat 4","Family Man 3","Sacred Games 3","Farzi 2","Paatal Lok 2","Aspirants 2","Kota Factory 3","Panchayat 5","Delhi Crime 3"],
"song": ["Arijit Singh New Song"],
"short": ["Indian Viral Short"],
"my": [],
}
def make_1000(cat, base):
    lst = list(NEWS.get(cat, []))
    for b in base:
        if b not in lst: lst.append(b)
    part = 1
    while len(lst) < 1050 and part <= 40:
        for b in base:
            if len(lst) >= 1050: break
            t = f"{b} - Part {part}"
            if t not in lst: lst.append(t)
        part += 1
    return lst[:1050]

BASE = {
"indian": ["Sholay","Lagaan","Dangal","3 Idiots","PK","Bajrangi Bhaijaan","Pathaan","Jawan","Animal","Gadar 2","Drishyam","Andhadhun","Stree","Raazi","Sanju","Uri","Chhichhore","Tanhaji","War","Kabir Singh","Dabangg","Sultan","Chak De India","Gully Boy","Mother India","Hera Pheri","Dhamaal","Golmaal","Welcome","DDLJ","Dilwale","Mohabbatein","Kuch Kuch Hota Hai","Aashiqui 2","Jab We Met","Yeh Jawaani Hai Deewani","Devdas","Veer Zaara"],
"south": ["Pushpa","Pushpa 2","Baahubali","Baahubali 2","KGF","KGF 2","RRR","Jailer","Leo","Vikram","Master","Bigil","Mersal","Theri","Arjun Reddy","Geetha Govindam","Mahanati","Rangasthalam","Magadheera","Eega","Ala Vaikunthapurramuloo","Sarileru","Srimanthudu","Janatha Garage","Maharshi","Sarrainodu","DJ","Mirchi","Legend","Simha","Kalki 2898 AD","Devara","Coolie"],
"horror_indian": ["Stree","Stree 2","Bhool Bhulaiyaa","Bhool Bhulaiyaa 2","Bhool Bhulaiyaa 3","1920","Raaz","Bhoot","Pari","Tumbbad","Munjya","Shaitaan","Chhorii","Bulbbul","Roohi","Bhoot Police","Aatma","Haunted","13B","Bhoot Bangla","Veerana","Purana Mandir","Ragini MMS","Horror Story","Pizza","Darna Mana Hai","Vaastu Shastra","Alone","Ek Villain","Kaali Khuhi","Durgamati","Bhediya"],
"serial": ["Taarak Mehta Ka Ooltah Chashmah","Bhabhi Ji Ghar Par Hai","Jija Ji Chhat Par Hai","Happu Ki Ultan Paltan","Kapil Sharma Show","Khichdi","Sarabhai Vs Sarabhai","FIR","Chidiya Ghar","Anupamaa","Yeh Rishta Kya Kehlata Hai","Kumkum Bhagya","Bhagya Lakshmi","Ghum Hai Kisikey Pyaar Meiin","Imlie","Yeh Hai Mohabbatein","Naagin","Udaariyaan","Kundali Bhagya","Kasautii","Kyunki Saas Bhi Kabhi Bahu Thi","Saath Nibhaana Saathiya","Diya Aur Baati Hum","Balika Vadhu","Sasural Simar Ka","Mahabharat","Ramayan","Crime Patrol","CID","Shaktiman","Chandrakanta"],
"webseries": ["Mirzapur","Mirzapur 2","Mirzapur 3","Sacred Games","Sacred Games 2","Panchayat","Panchayat 2","Panchayat 3","Panchayat 4","Family Man","Family Man 2","Family Man 3","Paatal Lok","Paatal Lok 2","Farzi","Farzi 2","Aspirants","Aspirants 2","Kota Factory","Kota Factory 2","Kota Factory 3","Asur","Asur 2","Delhi Crime","Delhi Crime 2","Delhi Crime 3","Criminal Justice","Criminal Justice 2","Scam 1992","Scam 2003","Jamtara","Jamtara 2","She","Khakee","Dahaad","Gullak","Gullak 4","TVF Pitchers","TVF Pitchers 2","Permanent Roommates","College Romance","Hostel Daze","Aarya","Aarya 2","Aarya 3","Special Ops","Special Ops 2","Breathe","Breathe 2","Inside Edge","Inside Edge 2","Made In Heaven","Made In Heaven 2","Four More Shots Please","Mismatched","Mismatched 2","Little Things","Panchayat 5"],
"song": ["Kishore Kumar Song","Lata Mangeshkar Song","Mohammed Rafi Song","Arijit Singh Song","Shreya Ghoshal Song","Kumar Sanu Song","Udit Narayan Song","Sonu Nigam Song","Neha Kakkar Song","Badshah Song","Honey Singh Song","Jubin Nautiyal Song","Alka Yagnik Song","Anuradha Paudwal Song","Sadhana Sargam Song","Sunidhi Chauhan Song","Atif Aslam Song","Rahat Fateh Ali Song","Armaan Malik Song","Shreya Ghoshal 2"],
"short": ["Indian Comedy Short","Indian Dance Short","Gaon Short","Taarak Mehta Short","Bhabhi Ji Short","Indian Viral Short","Desi Comedy Short","Indian Funny Short","Indian Dance Reel","Indian Comedy Reel","Gaon Ki Life Short","Mumbai Short","Delhi Short","UP Short","Bihar Short"],
"my": [],
}
MOVIES = {k: make_1000(k, v) for k,v in BASE.items()}
TITLES = {"indian":"Indian Movie - Bollywood","south":"South Indian Movie","horror_indian":"Indian Horror Movie","serial":"Indian Serial","webseries":"Web Series - NK Videos","song":"Indian Song","short":"Short Video","my":"Meri Upload"}
COLORS = {"indian":"linear-gradient(135deg,#ff512f,#dd2476)","south":"linear-gradient(135deg,#f7971e,#ff6a00)","horror_indian":"linear-gradient(135deg,#000000,#8b0000)","serial":"linear-gradient(135deg,#4a00e0,#8e2de2)","webseries":"linear-gradient(135deg,#fc4a1a,#f7b733)","song":"linear-gradient(135deg,#11998e,#38ef7d)","short":"linear-gradient(135deg,#2193b0,#6dd5ed)","my":"linear-gradient(135deg,#333,#777)"}
def W(p): return f"https://upload.wikimedia.org/wikipedia/en/{p}"
REAL = {
"Sholay": W("5/52/Sholay-poster.jpg"),"Lagaan": W("b/b6/Lagaan.jpg"),"Dangal": W("9/99/Dangal_Poster.jpg"),"3 Idiots": W("d/df/3_idiots_poster.jpg"),
"Stree": W("4/4f/Stree_-_2018_Movie_Poster.jpg"),"Pushpa": W("7/75/Pushpa_-_The_Rise_%282021_film%29.jpg"),"Baahubali": W("5/5c/Baahubali_The_Beginning_poster.jpg"),
"RRR": W("d/d7/RRR_Poster.jpg"),"KGF": W("4/44/K.G.F._Chapter_1_poster.jpg"),"Taarak Mehta Ka Ooltah Chashmah": W("e/e2/Taarak_Mehta_Ka_Ooltah_Chashmah.jpg"),
"Dilwale Dulhania Le Jayenge": W("8/80/Dilwale_Dulhania_Le_Jayenge_poster.jpg"),"Kabir Singh": W("d/dc/Kabir_Singh_poster.jpg"),"Aashiqui 2": W("f/f3/Aashiqui_2_poster.jpg"),
"Bhool Bhulaiyaa": W("1/1e/Bhool_Bhulaiyaa_poster.jpg"),"Tumbbad": W("9/96/Tumbbad_poster.jpg"),"Munjya": W("6/6a/Munjya_poster.jpg"),
"Jawan": W("3/3a/Jawan_film_poster.jpg"),"Pathaan": W("1/11/Pathaan_poster.jpg"),"Animal": W("c/c3/Animal_2023_film_poster.jpg"),
"Gadar 2": W("5/5a/Gadar_2_poster.jpg"),"Chhaava": W("a/a1/Chhaava_poster.jpg"),"Sikandar": W("2/2e/Sikandar_2025_film_poster.jpg"),
"Mirzapur": W("a/a0/Mirzapur_poster.jpg"),"Panchayat": W("c/c3/Panchayat_poster.jpg"),"Sacred Games": W("3/3e/Sacred_Games_poster.jpg"),"Family Man": W("a/a1/The_Family_Man_poster.jpg"),
}
HORROR_REAL = {"Stree","Bhool Bhulaiyaa","Tumbbad","Munjya"}
WIKI = {
"PK":"PK_(film)","Bajrangi Bhaijaan":"Bajrangi_Bhaijaan","Gadar 2":"Gadar_2","Drishyam":"Drishyam","Andhadhun":"Andhadhun","Raazi":"Raazi","Sanju":"Sanju","Uri":"Uri:_The_Surgical_Strike","Chhichhore":"Chhichhore","Tanhaji":"Tanhaji","War":"War_(2019_film)","Dabangg":"Dabangg","Sultan":"Sultan_(2016_film)","Chak De India":"Chak_De!_India","Gully Boy":"Gully_Boy","Mother India":"Mother_India","Hera Pheri":"Hera_Pheri_(2000_film)","Dhamaal":"Dhamaal","Golmaal":"Golmaal:_Fun_Unlimited","Welcome":"Welcome_(2007_film)","DDLJ":"Dilwale_Dulhania_Le_Jayenge","Dilwale":"Dilwale_(2015_film)","Mohabbatein":"Mohabbatein","Kuch Kuch Hota Hai":"Kuch_Kuch_Hota_Hai","Jab We Met":"Jab_We_Met","Yeh Jawaani Hai Deewani":"Yeh_Jawaani_Hai_Deewani","Devdas":"Devdas_(2002_Hindi_film)","Veer Zaara":"Veer-Zaara",
"Pushpa 2":"Pushpa_2:_The_Rule","Baahubali 2":"Baahubali_2:_The_Conclusion","KGF 2":"K.G.F:_Chapter_2","Jailer":"Jailer_(2023_film)","Leo":"Leo_(2023_Indian_film)","Vikram":"Vikram_(2022_film)","Master":"Master_(2021_film)","Bigil":"Bigil","Mersal":"Mersal","Theri":"Theri","Arjun Reddy":"Arjun_Reddy","Geetha Govindam":"Geetha_Govindam","Mahanati":"Mahanati","Rangasthalam":"Rangasthalam","Magadheera":"Magadheera","Eega":"Eega","Ala Vaikunthapurramuloo":"Ala_Vaikunthapurramuloo","Sarileru":"Sarileru_Neekevvaru","Srimanthudu":"Srimanthudu","Janatha Garage":"Janatha_Garage","Maharshi":"Maharshi_(2019_film)","Sarrainodu":"Sarrainodu","DJ":"DJ_(2017_film)","Mirchi":"Mirchi_(film)","Legend":"Legend_(2014_film)","Simha":"Simha_(film)","Kalki 2898 AD":"Kalki_2898_AD","Devara":"Devara:_Part_1","Coolie":"Coolie_(2025_film)",
"Bhool Bhulaiyaa 2":"Bhool_Bhulaiyaa_2","Bhool Bhulaiyaa 3":"Bhool_Bhulaiyaa_3","1920":"1920_(film)","Raaz":"Raaz_(2002_film)","Bhoot":"Bhoot_(film)","Pari":"Pari_(2018_film)","Shaitaan":"Shaitaan_(2024_film)","Chhorii":"Chhorii","Bulbbul":"Bulbbul","Roohi":"Roohi","Bhoot Police":"Bhoot_Police","Haunted":"Haunted_-_3D","13B":"13B","Ragini MMS":"Ragini_MMS","Horror Story":"Horror_Story_(film)","Pizza":"Pizza_(2014_film)","Darna Mana Hai":"Darna_Mana_Hai","Vaastu Shastra":"Vaastu_Shastra_(film)","Alone":"Alone_(2015_Hindi_film)","Ek Villain":"Ek_Villain","Kaali Khuhi":"Kaali_Khuhi","Durgamati":"Durgamati","Bhediya":"Bhediya",
"Bhabhi Ji Ghar Par Hai":"Bhabhi_Ji_Ghar_Par_Hai","Mahabharat":"Mahabharat_(1988_TV_series)","Ramayan":"Ramayan_(1987_TV_series)","CID":"CID_(Indian_TV_series)",
"Mirzapur":"Mirzapur_(TV_series)","Mirzapur 2":"Mirzapur_(TV_series)","Mirzapur 3":"Mirzapur_(TV_series)","Panchayat":"Panchayat_(TV_series)","Panchayat 2":"Panchayat_(TV_series)","Panchayat 3":"Panchayat_(TV_series)","Panchayat 4":"Panchayat_(TV_series)","Family Man":"The_Family_Man_(Indian_TV_series)","Family Man 2":"The_Family_Man_(Indian_TV_series)","Sacred Games":"Sacred_Games_(TV_series)","Paatal Lok":"Paatal_Lok","Farzi":"Farzi_(TV_series)","Aspirants":"Aspirants_(TV_series)","Kota Factory":"Kota_Factory","Asur":"Asur_(TV_series)","Delhi Crime":"Delhi_Crime","Criminal Justice":"Criminal_Justice_(Indian_TV_series)","Scam 1992":"Scam_1992","Scam 2003":"Scam_2003","Jamtara":"Jamtara_–_Sabka_Number_Aayega","Khakee":"Khakee:_The_Bihar_Chapter","Dahaad":"Dahaad","Gullak":"Gullak","Aarya":"Aarya_(TV_series)","Special Ops":"Special_OPS_(TV_series)","Breathe":"Breathe_(TV_series)","Inside Edge":"Inside_Edge","Made In Heaven":"Made_in_Heaven_(TV_series)","Mismatched":"Mismatched_(TV_series)",
}
def get_poster(name, cat):
    c = clean(name)
    if name in poster_map: return f"/posters/{poster_map[name]}"
    if c in poster_map: return f"/posters/{poster_map[c]}"
    if c in REAL:
        if cat=="horror_indian" and c not in HORROR_REAL: return ""
        return REAL[c]
    if cat=="horror_indian": return ""
    if c in poster_cache: return poster_cache[c]
    wiki = WIKI.get(c)
    if wiki:
        try:
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(wiki)}"
            req = urllib.request.Request(url, headers={'User-Agent':'NKVideos/1.0'})
            data = json.loads(urllib.request.urlopen(req, timeout=4).read().decode())
            thumb = data.get('thumbnail',{}).get('source','')
            if thumb:
                poster_cache[c]=thumb; save_file('poster_cache.json', poster_cache)
                return thumb
        except: pass
    return ""
def card(name, cat):
    show = clean(name)
    poster = get_poster(name, cat)
    bg = COLORS.get(cat, COLORS["indian"])
    if poster:
        top = f'''<div style="position:relative;height:280px;overflow:hidden"><img src="{poster}" loading="lazy" style="width:100%;height:100%;object-fit:cover"><div style="position:absolute;top:10px;right:10px;background:red;color:white;padding:6px 12px;border-radius:20px;font-weight:bold;font-size:13px">NK Videos</div><div style="position:absolute;left:0;right:0;bottom:0;background:linear-gradient(transparent,#000d);padding:30px 10px 10px"><b style="color:white;font-size:20px">{show}</b><p style="color:#ffcc00;font-size:12px;font-weight:bold">NK Videos</p></div></div>'''
    else:
        top = f'''<div style="background:{bg};height:280px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:15px"><b style="color:white;font-size:38px;line-height:1.1;text-transform:uppercase">{show}</b><p style="color:#ffcc00;font-size:16px;font-weight:bold;margin-top:12px">NK Videos</p><p style="color:#ffffffcc;font-size:12px">{TITLES[cat]}</p></div>'''
    return f'''<div style="background:white;border-radius:15px;overflow:hidden;box-shadow:0 2px 8px #ddd">{top}<div style="padding:10px"><a href="/watch?t={urllib.parse.quote(name)}&cat={cat}" style="background:red;color:white;padding:12px;border-radius:20px;text-decoration:none;font-weight:bold;font-size:13px;display:block;text-align:center">NK Video Dekhne Ke Liye Yahan Click Karen</a><a href="/upload_poster?name={urllib.parse.quote(name)}" style="display:block;text-align:center;font-size:11px;color:#888;margin-top:6px">Poster Lagao</a></div></div>'''
def card_my(f):
    return f'''<div style="background:white;border-radius:15px;padding:18px"><b>{f}</b><br><br><a href="/my_watch?f={urllib.parse.quote(f)}" style="background:#22c55e;color:white;padding:12px;border-radius:20px;text-decoration:none;font-weight:bold;display:block;text-align:center">Dekho</a></div>'''
def btns(active):
    b=""
    for k in MOVIES.keys():
        st="background:black;color:white" if k==active else "background:#eee;color:black"
        b+=f'<a href="/?cat={k}" style="{st};padding:8px 14px;border-radius:20px;text-decoration:none;font-weight:bold;white-space:nowrap">{TITLES[k]}</a> '
    return f'<div style="display:flex;gap:8px;overflow-x:auto;padding-bottom:10px">{b}</div>'
@app.route('/')
def home():
    cat=request.args.get('cat','all'); page=int(request.args.get('page',1))
    if cat=='my':
        body=f'<h3>Meri Upload</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">{"".join([card_my(f) for f in uploaded]) or "<p>Abhi Koi Nahi</p>"}</div>'
    elif cat=='all':
        body=""
        for k in ["indian","south","horror_indian","serial","webseries","song","short"]:
            body+=f'<h3>{TITLES[k]} - Total {len(MOVIES[k])} Hai - <a href="/?cat={k}" style="color:red">Sab Dekho</a></h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">{"".join([card(t,k) for t in MOVIES[k][:20]])}</div><br>'
    else:
        all_m=MOVIES.get(cat,[]); start=(page-1)*100; movies=all_m[start:start+100]
        body=f'<h3>{TITLES.get(cat,"")} - Total {len(all_m)} Hai - Page {page} - 100 Dikh Raha Hai</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">{"".join([card(t,cat) for t in movies])}</div><div style="display:flex;justify-content:space-between;margin:20px 0"><a href="/?cat={cat}&page={max(1,page-1)}" style="background:#eee;padding:12px 20px;border-radius:25px;text-decoration:none;color:black;font-weight:bold">Pehle 100</a><a href="/?cat={cat}&page={page+1}" style="background:black;color:white;padding:12px 20px;border-radius:25px;text-decoration:none;font-weight:bold">Agli 100 Movie</a></div>'
    return f'''<body style="margin:0;background:#f9f9f9;font-family:sans-serif"><div style="max-width:900px;margin:0 auto;padding:12px"><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px"><b style="font-size:26px">▶️ <span style="color:red">NK</span> <span style="color:black">Videos</span></b><div><a href="/reels" style="background:black;color:white;padding:12px 18px;border-radius:25px;text-decoration:none;font-weight:bold">Reels</a> <a href="/upload" style="background:red;color:white;padding:12px 18px;border-radius:25px;text-decoration:none;font-weight:bold">Upload</a></div></div><form action="/search" method="GET" style="display:flex;margin:12px 0"><input type="text" name="q" placeholder="Likho - Mirzapur, Panchayat, Taarak Mehta, Stree, Pushpa..." required style="flex:1;padding:14px;border-radius:25px 0 0 25px;border:2px solid #ddd"><button style="background:red;color:white;border:none;padding:14px 20px;border-radius:0 25px 25px 0;font-weight:bold">Search</button></form><div style="display:flex;gap:8px;overflow-x:auto;padding-bottom:10px"><a href="/?cat=all" style="background:black;color:white;padding:8px 14px;border-radius:20px;text-decoration:none;font-weight:bold;white-space:nowrap">Sab Ek Saath</a> {btns(cat)}</div>{body}</div></body>'''
@app.route('/upload_poster', methods=['GET','POST'])
def upload_poster():
    name=request.args.get('name','')
    if request.method=='POST':
        f=request.files.get('poster'); nm=request.form.get('name',''); url=request.form.get('url','').strip()
        if f and f.filename:
            fn = nm.replace(' ','_').replace('/','_') + '.jpg'
            f.save(os.path.join('posters', fn)); poster_map[nm]=fn; save_file('poster_map.json', poster_map)
            return redirect('/?cat=horror_indian')
        if url:
            import urllib.request
            try:
                fn = nm.replace(' ','_').replace('/','_') + '.jpg'
                req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
                open(os.path.join('posters', fn),'wb').write(urllib.request.urlopen(req, timeout=10).read())
                poster_map[nm]=fn; save_file('poster_map.json', poster_map)
                return redirect('/?cat=horror_indian')
            except: pass
    return f'''<body style="margin:0;background:#f9f9f9;font-family:sans-serif;padding:20px"><div style="max-width:500px;margin:0 auto;background:white;padding:25px;border-radius:20px"><a href="/">Back</a><h2>{clean(name)} Ka Asli Poster Lagao</h2><p>1. Google Me Likho - <b>{clean(name)} Poster</b><br>2. Poster Download Karo / Link Copy Karo<br>3. Yahan Upload Karo!</p><form method="POST" enctype="multipart/form-data"><input type="hidden" name="name" value="{name}"><input type="file" name="poster" accept="image/*" style="width:100%;padding:12px;background:#eee;border-radius:12px"><br><br><button style="width:100%;background:red;color:white;padding:16px;border:none;border-radius:15px;font-weight:bold">POSTER SAVE KARO</button></form><br><form method="POST"><input type="hidden" name="name" value="{name}"><input type="text" name="url" placeholder="Poster Ka Link Paste Karo..." style="width:100%;padding:14px;border-radius:12px;border:2px solid #ddd"><br><br><button style="width:100%;background:black;color:white;padding:16px;border:none;border-radius:15px;font-weight:bold">LINK SE LAGAO</button></form></div></body>'''
@app.route('/search')
def search():
    q=request.args.get('q','').lower(); cards=""
    for cat, lst in MOVIES.items():
        for t in lst:
            if q in t.lower(): cards+=card(t,cat)
            if len(cards)>20000: break
    if not cards: cards=card(request.args.get('q',''), 'indian')
    return f'''<body style="margin:0;background:#f9f9f9;font-family:sans-serif"><div style="max-width:900px;margin:0 auto;padding:12px"><a href="/">Back</a><h2>"{q}" - NK Videos</h2><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">{cards}</div></div></body>'''
@app.route('/watch')
def watch():
    t=request.args.get('t','Movie'); cat=request.args.get('cat','indian'); show=clean(t)
    bg=COLORS.get(cat, COLORS["indian"]); poster=get_poster(t, cat)
    if poster:
        img=f'<div style="position:relative;display:inline-block"><img src="{poster}" style="width:250px;border-radius:15px"><div style="position:absolute;top:10px;right:10px;background:red;color:white;padding:6px 12px;border-radius:20px;font-weight:bold;font-size:13px">NK Videos</div></div>'
    else:
        img=f'<div style="background:{bg};width:250px;height:350px;margin:0 auto;border-radius:15px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:15px"><b style="font-size:32px;color:white;text-transform:uppercase">{show}</b><p style="color:#ffcc00;font-weight:bold">NK Videos</p></div>'
    q = urllib.parse.quote(show + " full movie")
    q2 = urllib.parse.quote(show + " full episode")
    return f'''<body style="margin:0;background:#111;font-family:sans-serif;color:white"><div style="max-width:700px;margin:0 auto;padding:15px"><a href="/?cat={cat}" style="color:white;text-decoration:none;font-weight:bold">Back</a><br><br><div style="text-align:center">{img}<h2>{show} - NK Videos</h2></div><div style="background:black;border-radius:15px;padding:25px;text-align:center"><b style="font-size:22px">▶️ NK Videos - {show}</b><br><br><a href="https://www.youtube.com/results?search_query={q}" target="_blank" style="background:red;color:white;padding:18px 28px;border-radius:30px;text-decoration:none;font-weight:bold;font-size:18px;display:inline-block">▶️ VIDEO CHALAO</a><p style="color:#aaa;margin-top:12px">Button Dabate Hi Video Khul Jayega!</p></div><br><div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap"><a href="https://www.youtube.com/results?search_query={q}" target="_blank" style="background:red;color:white;padding:16px 22px;border-radius:30px;text-decoration:none;font-weight:bold">NK Ka "{show}" Full Video Dekho</a><a href="https://www.youtube.com/results?search_query={q2}" target="_blank" style="background:white;color:black;padding:16px 22px;border-radius:30px;text-decoration:none;font-weight:bold">Full Episode Dekho</a></div><br><div style="background:#222;padding:15px;border-radius:15px"><b>Iske Aur Video - NK Videos</b><br><br><a href="https://www.youtube.com/results?search_query={urllib.parse.quote(show+' trailer')}" target="_blank" style="color:#ffcc00">▶️ {show} Trailer</a><br><br><a href="https://www.youtube.com/results?search_query={urllib.parse.quote(show+' songs')}" target="_blank" style="color:#ffcc00">🎵 {show} Songs</a><br><br><a href="https://www.youtube.com/results?search_query={urllib.parse.quote(show+' comedy scenes')}" target="_blank" style="color:#ffcc00">😂 {show} Comedy Scenes</a></div><br><div style="text-align:center"><a href="/upload_poster?name={urllib.parse.quote(t)}" style="color:#ffcc00">Iska Asli Poster Lagao</a></div></div></body>'''
@app.route('/reels')
def reels():
    vids=[("https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4","@Rahul","Indian Comedy Reel")]
    html=""
    for f in reels_up:
        html+=f'''<div class="reel" style="height:100vh;position:relative;background:#000;scroll-snap-align:start"><video src="/reels_upload/{urllib.parse.quote(f)}" loop playsinline style="width:100%;height:100%;object-fit:cover"></video><div style="position:absolute;left:12px;bottom:90px"><b>@Dost - NK Videos</b><p>{f}</p></div></div>'''
    for url,n,t in vids:
        html+=f'''<div class="reel" style="height:100vh;position:relative;background:#000;scroll-snap-align:start"><video src="{url}" loop playsinline style="width:100%;height:100%;object-fit:cover"></video><div style="position:absolute;left:12px;bottom:90px"><b>{n} - NK Videos</b><p>{t}</p></div></div>'''
    return f'''<head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;background:black;font-family:sans-serif;color:white;overflow:hidden"><div style="position:fixed;top:0;left:0;right:0;z-index:30;max-width:480px;margin:0 auto;display:flex;justify-content:space-between;padding:12px;background:linear-gradient(#000a,transparent)"><a href="/" style="color:white;text-decoration:none;font-weight:bold">Home - NK Videos</a><a href="/upload?type=reel" style="background:red;color:white;padding:8px 14px;border-radius:20px;text-decoration:none;font-weight:bold">Reels Upload Karo</a></div><div id="startScreen" onclick="startReels()" style="position:fixed;top:0;left:0;right:0;bottom:0;background:#000e;z-index:50;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:20px;cursor:pointer"><h2>NK Videos - Reels Dekhni Hai?</h2><div style="background:red;color:white;padding:20px 35px;border-radius:30px;font-size:22px;font-weight:bold;margin-top:15px">REELS START KARO</div></div><div style="height:100vh;overflow-y:scroll;scroll-snap-type:y mandatory;max-width:480px;margin:0 auto">{html}</div><script>let started=false;function startReels(){{started=true;document.getElementById('startScreen').style.display='none';let f=document.querySelector('video');f.muted=false;f.volume=1;f.play();}}let obs=new IntersectionObserver(es=>{{es.forEach(e=>{{let v=e.target.querySelector('video');if(e.isIntersecting && started){{v.muted=false;v.volume=1;v.play().catch(()=>{{}});}}else{{v.pause();}}}})}},{{threshold:0.6}});document.querySelectorAll('.reel').forEach(r=>obs.observe(r));</script></body>'''
@app.route('/upload', methods=['GET','POST'])
def upload():
    typ=request.args.get('type','movie')
    if request.method=='POST':
        f=request.files.get('video'); typ2=request.form.get('type','movie')
        if f and f.filename:
            name=f.filename.replace(' ','_')
            if typ2=='reel':
                f.save(os.path.join('reels_upload', name))
                if name not in reels_up: reels_up.insert(0,name); save_file('my_reels.json',reels_up)
                return redirect('/reels')
            else:
                f.save(os.path.join('uploads', name))
                if name not in uploaded: uploaded.insert(0,name); save_file('my_uploads.json',uploaded)
                return redirect('/?cat=my')
    return f'''<body style="margin:0;background:#f9f9f9;font-family:sans-serif;padding:20px;text-align:center"><div style="max-width:500px;margin:0 auto"><a href="/" style="float:left;text-decoration:none;font-weight:bold;color:black">Back</a><br><br><h1>Upload Karo - NK Videos</h1><div style="display:flex;gap:10px;justify-content:center"><a href="/upload?type=movie" style="background:{'black;color:white' if typ=='movie' else '#eee;color:black'};padding:12px 20px;border-radius:25px;text-decoration:none;font-weight:bold">Movie</a><a href="/upload?type=reel" style="background:{'black;color:white' if typ=='reel' else '#eee;color:black'};padding:12px 20px;border-radius:25px;text-decoration:none;font-weight:bold">Reels</a></div><br><form method="POST" enctype="multipart/form-data" style="background:white;padding:25px;border-radius:20px"><input type="hidden" name="type" value="{typ}"><input type="file" name="video" accept="video/*" required style="width:100%;padding:15px;background:#eee;border-radius:12px"><br><br><button style="width:100%;background:red;color:white;padding:18px;border:none;border-radius:15px;font-size:18px;font-weight:bold">UPLOAD KARO</button></form></div></body>'''
@app.route('/my_watch')
def my_watch():
    fname=request.args.get('f','')
    return f'''<body style="margin:0;background:#111;font-family:sans-serif;color:white"><div style="max-width:900px;margin:0 auto;padding:12px"><a href="/?cat=my" style="color:white;text-decoration:none;font-weight:bold">Back</a><br><br><video src="/uploads/{urllib.parse.quote(fname)}" controls autoplay style="width:100%;border-radius:15px;background:black"></video><h2>{fname} - NK Videos</h2></div></body>'''
@app.route('/uploads/<path:filename>')
def upf(filename): return send_from_directory('uploads', filename)
@app.route('/reels_upload/<path:filename>')
def rupf(filename): return send_from_directory('reels_upload', filename)
@app.route('/posters/<path:filename>')
def pf(filename): return send_from_directory('posters', filename)
if __name__ == '__main__': app.run(host='0.0.0.0', port=5001)