from peewee import (
    SqliteDatabase,
    Model,
    CharField,
    TextField,
    DateTimeField,
    ForeignKeyField,
    BooleanField,
)
from flask_login import UserMixin
import datetime

db = SqliteDatabase("tsugulog.db")


class User(UserMixin, Model):
    username = CharField(unique=True)
    email = CharField(unique=True)
    password = CharField()
    profile_image = CharField(default="default_profile.png")
    bio = TextField(null=True)
    created_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        database = db


# models.py の Post クラスを以下に差し替え
class Post(Model):
    user = ForeignKeyField(User, backref='posts')
    content_type = CharField()
    file_path = CharField()
    file_path_2 = CharField(null=True)
    # 追加：解析済み動画の保存先
    analyzed_file_path = CharField(null=True)
    caption = TextField()
    is_comparison = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        database = db


class Like(Model):
    user = ForeignKeyField(User, backref="likes")
    post = ForeignKeyField(Post, backref="likes")

    class Meta:
        database = db
        indexes = ((("user", "post"), True),)


class Follow(Model):
    from_user = ForeignKeyField(User, backref="following")
    to_user = ForeignKeyField(User, backref="followers")

    class Meta:
        database = db
