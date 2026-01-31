import os

files = {
    "requirements.txt": """flask==3.0.0\nflask-login==0.6.3\nflask-wtf==1.2.1\npeewee==3.17.0\npillow==10.1.0\nemail-validator""",
    "models.py": """# (上のmodels.pyの内容をここにコピーしてください)""",
    "forms.py": """# (上のforms.pyの内容をここにコピーしてください)""",
    "app.py": """# (上のapp.pyの内容をここにコピーしてください)""",
    "templates/base.html": """# (上のbase.htmlの内容をここにコピーしてください)""",
    "templates/index.html": """# (上のindex.htmlの内容をここにコピーしてください)""",
    "templates/login.html": """# (上のlogin.htmlの内容をここにコピーしてください)""",
    "templates/register.html": """# (上のregister.htmlの内容をここにコピーしてください)""",
    "templates/post_create.html": """# (上のpost_create.htmlの内容をここにコピーしてください)""",
}

# フォルダ作成
os.makedirs("static/uploads", exist_ok=True)
os.makedirs("templates", exist_ok=True)

# ファイル書き出し
for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("プロジェクトファイルが生成されました。")
