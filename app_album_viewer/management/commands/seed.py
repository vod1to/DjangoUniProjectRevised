from django.core.management.base import BaseCommand
from django.core.files.images import ImageFile
import json
from datetime import date
from app_album_viewer.models import UserProfile, Song, Album, Comment
from django.contrib.auth.models import User
from pathlib import Path
import uuid
from PIL import Image

ROOT_DIR = Path('sample_data')


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        Song.objects.all().delete()
        User.objects.all().delete()
        Album.objects.all().delete()

        # Should be empty due to CASCADE
        assert not UserProfile.objects.all()
        assert not Comment.objects.all()

        with open(ROOT_DIR / 'sample_data.json') as json_file:
            sample_data = json.load(json_file)
        for album in sample_data['albums']:
            image_path = album['cover']
            if image_path is not None:
                coverImage = ImageFile(
                    open(ROOT_DIR / image_path, 'rb'), name=image_path)
            album_instance = Album.objects.create(
                title=album['title'],
                description=album['description'],
                artist=album['artist'],
                price=album['price'],
                format=album['format'],
                releaseDate=album['release_date'],
                cover=coverImage
            )
            for comments in album['comments']:
                Comment.objects.create(
                    Commenter=comments.get('user__display_name', " "),
                    message=comments.get('message', " "),
                    albums=album_instance
                )
        for songs in sample_data['songs']:
            song_instance = Song.objects.create(
                Title=songs['title'],
                Runtime=songs['runtime'],
            )
            for albums in songs['albums']:
                song_instance.albums.set(Album.objects.filter(title=albums))
        User.objects.create_superuser(username='admin', password='password')
