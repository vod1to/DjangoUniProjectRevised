from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from django.utils.text import slugify
from PIL import Image
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator
import datetime
from datetime import timedelta


# Create your models here.
# Validate date
def validate_albumReleaseDate(value):
    max_future_date = datetime.date.today() + timedelta(days=365 *
                                                        3)  # Add 3 years in days
    if value > max_future_date:
        raise ValidationError(_('Too far into the future!'))

# Validate year


def validate_price(value):
    if value < 0:
        raise ValidationError(_('Price cant be below 0'))

# Extend user model


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    display_name = models.CharField(
        max_length=20, unique=True, validators=[MinLengthValidator(4)])

# Album model


class Album(models.Model):
    class MediaFormat(models.TextChoices):
        CD = 'CD', _('CD')
        DigitalDownload = 'Digital Download', _('Digital Download')
        Vinyl = 'Vinyl', _('Vinyl')
    cover = models.ImageField(validators=[FileExtensionValidator(
        allowed_extensions=['jpg', 'jpeg', 'png'])], upload_to='album_covers/')
    title = models.CharField(max_length=50, validators=[
        MinLengthValidator(3)])
    description = models.TextField(default='None', max_length=1000)
    artist = models.CharField(default='Unknown', validators=[
        MinLengthValidator(1)], max_length=100)
    price = models.DecimalField(
        max_digits=6, decimal_places=2, validators=[validate_price])
    format = models.CharField(
        max_length=20,
        choices=MediaFormat.choices
    )
    releaseDate = models.DateField(default=datetime.date.today, validators=[
                                   validate_albumReleaseDate])
    slug = models.SlugField(unique=True)

    def save(self, *args, **kwargs):
        # Uniqueify slug if same title
        if not self.slug:
            unique_slug = slugify(f"{self.title}")
            base_slug = unique_slug
            counter = 1
            while Album.objects.filter(slug=unique_slug).exists():
                unique_slug = f"{base_slug}-{counter}"
            self.slug = unique_slug
        super().save(*args, **kwargs)
        img = Image.open(self.cover.path)
        # Give default if image field is empty
        if img is None:
            img = Image.open("default.jpg")
            img.save(self.cover.path)
        # Resize the image if its too big for the website
        elif img.height > 400 or img.width > 400:
            output_size = (400, 400)
            img.thumbnail(output_size)
            img.save(self.cover.path)

# Song model


class Song(models.Model):
    Title = models.TextField(max_length=500, validators =[MinLengthValidator(1)])
    Runtime = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    albums = models.ManyToManyField(Album)

# Comment model


class Comment(models.Model):
    message = models.TextField(max_length=500, validators=[
                               MinLengthValidator(1)])
    Commenter = models.TextField()
    albums = models.ForeignKey(Album, on_delete=models.CASCADE)
