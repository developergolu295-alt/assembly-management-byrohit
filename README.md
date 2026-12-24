# Assembly Studio Pro — Developer Rohit

Modern, multi-page School Assembly Management web app using Python Flask. It is database-free: app data is stored in `data/assembly_data.json`; uploaded media lives in `uploads/`.

## Pages & features
- Dashboard with assembly overview, upcoming run sheet, quick actions, and summary stats
- Prayer Studio: upload and play a school prayer video (the app itself does not insert ads)
- Anchoring Desk: upload and preview photos/scans of anchoring pages
- Assembly Planner: editable, reorderable agenda with presenter and duration; saves locally
- Script Pad: large anchoring script editor with autosave
- Announcements: create and save a bulletin list
- Readiness Checklist: tick off prayer, script, sound and lineup checks
- Memory Gallery: upload photos from events / assembly moments
- Settings: school branding/name
- Live timer, print mode, responsive layout, and Developer Rohit credit

## Run on Windows
Extract the ZIP, open PowerShell inside the `AssemblyStudio_Rohit_Pro` folder, then:
```powershell
py -m pip install -r requirements.txt
py app.py
```
Open `http://127.0.0.1:5000`.

## Troubleshooting
If PowerShell is in the wrong directory, use:
```powershell
cd "E:\Downloads\AssemblyStudio_Rohit_Pro"
dir
```
You should see `app.py`, `requirements.txt`, `templates`, `static`, `data`, and `uploads`. If you extracted elsewhere, use File Explorer's address bar to copy the actual path and replace the sample path above.

No database is required. Back up the complete folder to keep all media and JSON data. No login is included, so use locally or add authentication before public hosting.
