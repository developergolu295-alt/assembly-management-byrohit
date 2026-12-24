import os, json, uuid
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from werkzeug.utils import secure_filename

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data"/"assembly_data.json"
UPLOADS=ROOT/"uploads"
FOLDERS={"prayers":UPLOADS/"prayers","anchoring_pages":UPLOADS/"anchoring_pages","gallery":UPLOADS/"gallery"}
for p in [DATA.parent,*FOLDERS.values()]: p.mkdir(parents=True,exist_ok=True)

app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","assembly-studio-local-key-change-me")
app.config["MAX_CONTENT_LENGTH"]=600*1024*1024
VIDEOS={".mp4",".webm",".mov",".m4v"}
IMAGES={".png",".jpg",".jpeg",".webp",".gif"}

DEFAULT={"school_name":"My School","prayer":None,"pages":[],"gallery":[],"program":[
 {"id":"1","title":"School Prayer","person":"All students","duration":3},
 {"id":"2","title":"Thought of the Day","person":"Student Presenter","duration":2},
 {"id":"3","title":"News Headlines","person":"News Team","duration":3},
 {"id":"4","title":"National Pledge","person":"All students","duration":2}],
 "script":"Good morning respected Principal, teachers and my dear friends!\\n\\nWelcome to today's morning assembly. Let us begin with the school prayer.\\n\\nThought of the day:\\n\\nThank you, and have a wonderful day!",
 "announcements":[],"events":[],"checklist":[{"id":"a","title":"Prayer video checked","done":False},{"id":"b","title":"Anchoring script ready","done":False},{"id":"c","title":"Microphone and speakers tested","done":False},{"id":"d","title":"Students lined up","done":False}]}

def load():
    if not DATA.exists(): save(DEFAULT.copy()); return DEFAULT.copy()
    try:
        d=json.loads(DATA.read_text(encoding="utf-8"))
        for k,v in DEFAULT.items(): d.setdefault(k,v)
        return d
    except Exception: return DEFAULT.copy()
def save(d): DATA.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf-8")
def upload(file,folder,allowed,prefix):
    ext=Path(file.filename).suffix.lower()
    if ext not in allowed: return None
    name=f"{prefix}_{uuid.uuid4().hex[:12]}{ext}"
    file.save(FOLDERS[folder]/name)
    return name

@app.route("/")
def home(): return render_template("index.html",data=load(),section="dashboard")
@app.route("/prayer")
def prayer(): return render_template("prayer.html",data=load(),section="prayer")
@app.route("/anchoring")
def anchoring(): return render_template("anchoring.html",data=load(),section="anchoring")
@app.route("/planner")
def planner(): return render_template("planner.html",data=load(),section="planner")
@app.route("/script")
def script(): return render_template("script.html",data=load(),section="script")
@app.route("/announcements")
def announcements(): return render_template("announcements.html",data=load(),section="announcements")
@app.route("/checklist")
def checklist(): return render_template("checklist.html",data=load(),section="checklist")
@app.route("/gallery")
def gallery(): return render_template("gallery.html",data=load(),section="gallery")
@app.route("/settings")
def settings(): return render_template("settings.html",data=load(),section="settings")

@app.route("/upload/prayer",methods=["POST"])
def upload_prayer():
    f=request.files.get("video")
    if not f or not f.filename: flash("Choose a prayer video first.","error"); return redirect(url_for("prayer"))
    name=upload(f,"prayers",VIDEOS,"prayer")
    if not name: flash("Use MP4, WEBM, MOV or M4V format.","error"); return redirect(url_for("prayer"))
    d=load(); old=d.get("prayer"); d["prayer"]={"filename":name,"original":secure_filename(f.filename),"uploaded":datetime.now().strftime("%d %b %Y, %I:%M %p")}; save(d)
    if old:
        try:(FOLDERS["prayers"]/old["filename"]).unlink(missing_ok=True)
        except:pass
    flash("Prayer video saved. The app itself does not insert ads.","success"); return redirect(url_for("prayer"))
@app.route("/media/prayer/<path:filename>")
def prayer_media(filename): return send_from_directory(FOLDERS["prayers"],filename)
@app.route("/upload/page",methods=["POST"])
def upload_page():
    f=request.files.get("image"); title=request.form.get("title","").strip()[:100]
    if not f or not f.filename: flash("Choose a page photo.","error"); return redirect(url_for("anchoring"))
    name=upload(f,"anchoring_pages",IMAGES,"page")
    if not name: flash("Use JPG, PNG, WEBP or GIF.","error"); return redirect(url_for("anchoring"))
    d=load(); d["pages"].append({"id":uuid.uuid4().hex,"filename":name,"title":title or secure_filename(f.filename),"uploaded":datetime.now().strftime("%d %b %Y")}); save(d)
    flash("Anchoring page added.","success"); return redirect(url_for("anchoring"))
@app.route("/media/page/<path:filename>")
def page_media(filename): return send_from_directory(FOLDERS["anchoring_pages"],filename)
@app.route("/delete/page/<pid>",methods=["POST"])
def delete_page(pid):
    d=load(); item=next((x for x in d["pages"] if x["id"]==pid),None)
    if item:
        d["pages"]=[x for x in d["pages"] if x["id"]!=pid]; save(d)
        try:(FOLDERS["anchoring_pages"]/item["filename"]).unlink(missing_ok=True)
        except:pass
    return redirect(url_for("anchoring"))
@app.route("/upload/gallery",methods=["POST"])
def upload_gallery():
    f=request.files.get("image"); title=request.form.get("title","").strip()[:100]
    if not f or not f.filename: flash("Choose a photo.","error"); return redirect(url_for("gallery"))
    name=upload(f,"gallery",IMAGES,"photo")
    if not name: flash("Use JPG, PNG, WEBP or GIF.","error"); return redirect(url_for("gallery"))
    d=load(); d["gallery"].append({"id":uuid.uuid4().hex,"filename":name,"title":title or secure_filename(f.filename),"uploaded":datetime.now().strftime("%d %b %Y")}); save(d)
    flash("Photo added to assembly gallery.","success"); return redirect(url_for("gallery"))
@app.route("/media/gallery/<path:filename>")
def gallery_media(filename): return send_from_directory(FOLDERS["gallery"],filename)
@app.route("/delete/gallery/<pid>",methods=["POST"])
def delete_gallery(pid):
    d=load(); item=next((x for x in d["gallery"] if x["id"]==pid),None)
    if item:
        d["gallery"]=[x for x in d["gallery"] if x["id"]!=pid]; save(d)
        try:(FOLDERS["gallery"]/item["filename"]).unlink(missing_ok=True)
        except:pass
    return redirect(url_for("gallery"))

@app.route("/api/program",methods=["GET","POST"])
def api_program():
    d=load()
    if request.method=="POST":
        items=[]
        for x in (request.get_json(silent=True) or {}).get("items",[])[:60]:
            title=str(x.get("title","")).strip()[:100]
            if title: items.append({"id":str(x.get("id") or uuid.uuid4().hex),"title":title,"person":str(x.get("person","")).strip()[:80],"duration":max(1,min(180,int(x.get("duration",3) or 3)))})
        d["program"]=items; save(d); return jsonify(ok=True,items=items)
    return jsonify(items=d["program"])
@app.route("/api/script",methods=["POST"])
def api_script():
    d=load(); d["script"]=str((request.get_json(silent=True) or {}).get("script",""))[:50000]; save(d); return jsonify(ok=True,saved=datetime.now().strftime("%I:%M:%S %p"))
@app.route("/api/school",methods=["POST"])
def api_school():
    d=load(); d["school_name"]=str((request.get_json(silent=True) or {}).get("name","My School")).strip()[:120] or "My School"; save(d); return jsonify(ok=True)
@app.route("/api/announcements",methods=["POST"])
def api_announcements():
    d=load(); arr=(request.get_json(silent=True) or {}).get("items",[])[:40]
    d["announcements"]=[{"id":uuid.uuid4().hex,"text":str(x).strip()[:300]} for x in arr if str(x).strip()]; save(d); return jsonify(ok=True,items=d["announcements"])
@app.route("/api/checklist",methods=["POST"])
def api_checklist():
    d=load(); arr=(request.get_json(silent=True) or {}).get("items",[])
    d["checklist"]=[{"id":str(x.get("id","")),"title":str(x.get("title",""))[:160],"done":bool(x.get("done"))} for x in arr[:60]]; save(d); return jsonify(ok=True)
@app.route("/api/events",methods=["POST"])
def api_events():
    d=load(); arr=(request.get_json(silent=True) or {}).get("items",[])[:30]
    d["events"]=[{"id":uuid.uuid4().hex,"date":str(x.get("date",""))[:20],"title":str(x.get("title",""))[:120]} for x in arr if str(x.get("title","")).strip()]; save(d); return jsonify(ok=True,items=d["events"])
if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=True)
